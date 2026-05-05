"""
Train a custom spaCy NER model for medical entity extraction
WITH COMPREHENSIVE METRICS TRACKING
Entities: SYMPTOM, DISEASE, SEVERITY, DURATION
"""

import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
from spacy.scorer import Scorer
import random
from pathlib import Path
import sys
import time
from collections import defaultdict

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.utils import (
    load_config,
    load_training_data,
    setup_logging,
    ensure_dir,
    print_success,
    print_error,
    print_info
)

def split_train_dev_test(data, train_ratio=0.80, dev_ratio=0.10):
    """Split data into train/dev/test sets (80/10/10)"""
    random.shuffle(data)
    
    total = len(data)
    train_size = int(total * train_ratio)
    dev_size = int(total * dev_ratio)
    
    train_data = data[:train_size]
    dev_data = data[train_size:train_size + dev_size]
    test_data = data[train_size + dev_size:]
    
    return train_data, dev_data, test_data

def evaluate_model(nlp, test_data):
    """Evaluate model on test data and return detailed metrics"""
    scorer = Scorer()
    examples = []
    
    for text, annotations in test_data:
        # Skip sentences with very short entities
        entities = annotations.get('entities', [])
        has_short_entity = any((e[1] - e[0]) < 3 for e in entities)
        if has_short_entity:
            continue
        
        try:
            # CRITICAL FIX: Use nlp(text) to get predictions, not nlp.make_doc()
            predicted_doc = nlp(text)
            reference_doc = nlp.make_doc(text)
            example = Example.from_dict(reference_doc, annotations)
            # Replace the predicted doc with actual predictions
            example.predicted = predicted_doc
            examples.append(example)
        except:
            continue
    
    if not examples:
        return {
            'precision': 0.0,
            'recall': 0.0,
            'f1': 0.0,
            'per_entity': {}
        }
    
    scores = scorer.score(examples)
    
    # Extract per-entity metrics
    per_entity = {}
    if 'ents_per_type' in scores:
        for entity_type, metrics in scores['ents_per_type'].items():
            per_entity[entity_type] = {
                'precision': metrics.get('p', 0) * 100,
                'recall': metrics.get('r', 0) * 100,
                'f1': metrics.get('f', 0) * 100
            }
    
    return {
        'precision': scores.get('ents_p', 0) * 100,
        'recall': scores.get('ents_r', 0) * 100,
        'f1': scores.get('ents_f', 0) * 100,
        'per_entity': per_entity
    }

def print_metrics(iteration, n_iter, loss, metrics, elapsed_time, eta):
    """Print formatted metrics"""
    print("\n" + "="*80)
    print(f"📊 ITERATION {iteration}/{n_iter}")
    print("="*80)
    
    # Loss
    print(f"\n📉 Loss: {loss:.4f}")
    
    # Overall metrics
    print(f"\n📈 Overall Metrics:")
    print(f"   Precision: {metrics['precision']:.2f}%")
    print(f"   Recall:    {metrics['recall']:.2f}%")
    print(f"   F1-Score:  {metrics['f1']:.2f}%")
    
    # Per-entity metrics
    if metrics['per_entity']:
        print(f"\n📊 Per-Entity Metrics:")
        for entity_type, entity_metrics in sorted(metrics['per_entity'].items()):
            print(f"\n   {entity_type}:")
            print(f"      Precision: {entity_metrics['precision']:.2f}%")
            print(f"      Recall:    {entity_metrics['recall']:.2f}%")
            print(f"      F1-Score:  {entity_metrics['f1']:.2f}%")
    
    # Time metrics
    print(f"\n⏱️  Time:")
    print(f"   Elapsed:   {elapsed_time:.2f}s")
    print(f"   ETA:       {eta:.2f}s ({eta/60:.1f} min)")
    
    print("="*80)

def train_ner_model(config=None):
    """Train the NER model with comprehensive metrics"""
    
    # Load configuration
    if config is None:
        config = load_config()
    
    # Setup logging
    logger = setup_logging(config)
    
    # Get configuration
    model_config = config['model']
    base_model = model_config['base_model']
    output_dir = Path(config['paths']['models']['output']) / model_config['name']
    n_iter = model_config['training']['n_iter']
    dropout = model_config['training']['dropout']
    
    # Ensure output directory exists
    ensure_dir(str(output_dir))
    
    # Load training data
    print_info(f"Loading training data...")
    all_data = load_training_data(config)
    print_success(f"Loaded {len(all_data)} training examples")
    
    # Split into train/dev/test (80/10/10)
    print_info("Splitting data into train (80%), dev (10%), test (10%)...")
    train_data, dev_data, test_data = split_train_dev_test(all_data, train_ratio=0.80, dev_ratio=0.10)
    print_success(f"Train: {len(train_data)} examples, Dev: {len(dev_data)} examples, Test: {len(test_data)} examples")
    
    # Load the base model
    print_info(f"Loading base model: {base_model}")
    try:
        nlp = spacy.load(base_model)
        print_success("Base model loaded successfully")
    except:
        print_error(f"Could not load {base_model}")
        print_info("Please install it using: python -m spacy download en_core_web_md")
        return None
    
    # Get the NER component or create a new one
    if "ner" not in nlp.pipe_names:
        ner = nlp.add_pipe("ner", last=True)
    else:
        # Remove existing NER and create fresh one for our custom labels
        nlp.remove_pipe("ner")
        ner = nlp.add_pipe("ner", last=True)
    
    # Add labels to NER
    labels = model_config['labels']
    for label in labels:
        ner.add_label(label)
    
    print_info(f"Entity labels: {labels}")
    
    # Disable other pipes during training
    other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
    
    # Initialize the model with training data
    print_info("Initializing model with training data...")
    
    # Prepare examples for initialization (filter out problematic ones)
    init_examples = []
    for text, annotations in train_data[:200]:  # Use first 200 examples
        # Skip sentences with very short entities (< 3 chars) that cause alignment issues
        entities = annotations.get('entities', [])
        has_short_entity = any((e[1] - e[0]) < 3 for e in entities)
        if has_short_entity:
            continue
            
        doc = nlp.make_doc(text)
        try:
            example = Example.from_dict(doc, annotations)
            init_examples.append(example)
            if len(init_examples) >= 100:
                break
        except:
            continue
    
    # Initialize the NER component
    with nlp.disable_pipes(*other_pipes):
        nlp.initialize(lambda: init_examples)
    
    print_success(f"Model initialized successfully with {len(init_examples)} examples")
    
    # Training
    print("\n" + "="*80)
    print("🚀 STARTING TRAINING")
    print("="*80)
    print(f"\nConfiguration:")
    print(f"   Iterations: {n_iter}")
    print(f"   Dropout: {dropout}")
    print(f"   Batch size: 4-32 (compounding)")
    print(f"   Early stopping: Yes (patience=5)")
    print(f"   Train examples: {len(train_data)}")
    print(f"   Dev examples: {len(dev_data)}")
    print("\n" + "="*80)
    
    # Track metrics history
    metrics_history = []
    start_time = time.time()
    
    # Early stopping variables
    best_f1 = 0.0
    best_iteration = 0
    patience = 5
    patience_counter = 0
    early_stopped = False
    
    with nlp.disable_pipes(*other_pipes):
        optimizer = nlp.create_optimizer()
        
        for iteration in range(n_iter):
            iter_start_time = time.time()
            random.shuffle(train_data)
            losses = {}
            
            # Batch the training data
            batches = minibatch(train_data, size=compounding(4.0, 32.0, 1.001))
            
            for batch in batches:
                examples = []
                for text, annotations in batch:
                    # Skip sentences with very short entities that cause alignment issues
                    entities = annotations.get('entities', [])
                    has_short_entity = any((e[1] - e[0]) < 3 for e in entities)
                    if has_short_entity:
                        continue
                    
                    doc = nlp.make_doc(text)
                    try:
                        example = Example.from_dict(doc, annotations)
                        examples.append(example)
                    except:
                        # Skip examples that can't be converted
                        continue
                
                if examples:  # Only update if we have valid examples
                    nlp.update(examples, drop=dropout, losses=losses, sgd=optimizer)
            
            # Evaluate on dev set every 5 iterations
            if (iteration + 1) % 5 == 0 or iteration == 0 or iteration == n_iter - 1:
                metrics = evaluate_model(nlp, dev_data)
                metrics_history.append({
                    'iteration': iteration + 1,
                    'loss': losses['ner'],
                    **metrics
                })
                
                # Calculate time metrics
                iter_elapsed = time.time() - iter_start_time
                total_elapsed = time.time() - start_time
                avg_time_per_iter = total_elapsed / (iteration + 1)
                eta = avg_time_per_iter * (n_iter - iteration - 1)
                
                # Print metrics
                print_metrics(
                    iteration + 1,
                    n_iter,
                    losses['ner'],
                    metrics,
                    total_elapsed,
                    eta
                )
                
                # Log to file
                logger.info(f"Iteration {iteration + 1}/{n_iter} - Loss: {losses['ner']:.4f} - "
                           f"P: {metrics['precision']:.2f}% - R: {metrics['recall']:.2f}% - "
                           f"F1: {metrics['f1']:.2f}%")
                
                # Early stopping check
                current_f1 = metrics['f1']
                if current_f1 > best_f1:
                    best_f1 = current_f1
                    best_iteration = iteration + 1
                    patience_counter = 0
                    print(f"\n🎯 New best F1 score: {best_f1:.2f}% (iteration {best_iteration})")
                    # Save best model
                    nlp.to_disk(output_dir / "best_model")
                    logger.info(f"Saved best model at iteration {best_iteration}")
                else:
                    patience_counter += 1
                    print(f"\n⏳ No improvement for {patience_counter}/{patience} checks")
                    print(f"   Best F1: {best_f1:.2f}% at iteration {best_iteration}")
                    
                    if patience_counter >= patience:
                        print(f"\n🛑 EARLY STOPPING triggered!")
                        print(f"   No improvement for {patience} consecutive checks")
                        print(f"   Best F1: {best_f1:.2f}% at iteration {best_iteration}")
                        early_stopped = True
                        break
            else:
                # Just print loss for other iterations
                print(f"Iteration {iteration + 1}/{n_iter} - Loss: {losses['ner']:.4f}")
        
        if early_stopped:
            print("\n" + "="*80)
            print("⏹️  TRAINING STOPPED EARLY")
            print("="*80)
            print(f"\nStopped at iteration {iteration + 1}/{n_iter}")
            print(f"Best model from iteration {best_iteration} with F1: {best_f1:.2f}%")
            
            # Check if best model exists
            best_model_path = output_dir / "best_model"
            if best_model_path.exists():
                # Load best model
                nlp = spacy.load(best_model_path)
                print("Loaded best model for final evaluation")
            else:
                print("⚠️  No best model saved (F1 never improved from 0%)")
                print("   Using current model for evaluation")
        else:
            print("\n" + "="*80)
            print("✅ TRAINING COMPLETED!")
            print("="*80)
            print(f"\nCompleted all {n_iter} iterations")
            print(f"Best F1: {best_f1:.2f}% at iteration {best_iteration}")
    
    total_time = time.time() - start_time
    
    print("\n" + "="*80)
    print(f"Total training time: {total_time:.2f}s ({total_time/60:.1f} min)")
    
    # Final evaluation on dev set
    print("\n" + "="*80)
    print("📊 FINAL EVALUATION ON DEV SET")
    print("="*80)
    
    final_metrics = evaluate_model(nlp, dev_data)
    
    print(f"\n📈 Overall Performance:")
    print(f"   Precision: {final_metrics['precision']:.2f}%")
    print(f"   Recall:    {final_metrics['recall']:.2f}%")
    print(f"   F1-Score:  {final_metrics['f1']:.2f}%")
    
    print(f"\n📊 Per-Entity Performance:")
    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        if entity_type in final_metrics['per_entity']:
            metrics = final_metrics['per_entity'][entity_type]
            print(f"\n   {entity_type}:")
            print(f"      Precision: {metrics['precision']:.2f}%")
            print(f"      Recall:    {metrics['recall']:.2f}%")
            print(f"      F1-Score:  {metrics['f1']:.2f}%")
    
    # Print metrics progression
    print("\n" + "="*80)
    print("📈 METRICS PROGRESSION")
    print("="*80)
    print(f"\n{'Iter':>6} {'Loss':>10} {'Precision':>12} {'Recall':>12} {'F1-Score':>12}")
    print("-" * 80)
    for m in metrics_history:
        print(f"{m['iteration']:>6} {m['loss']:>10.4f} {m['precision']:>11.2f}% "
              f"{m['recall']:>11.2f}% {m['f1']:>11.2f}%")
    
    # Save the model
    print("\n" + "="*80)
    print("💾 SAVING MODEL")
    print("="*80)
    
    # Save final model
    nlp.to_disk(output_dir)
    print_success(f"Final model saved to: {output_dir}")
    
    # If we have a best model, copy it as well
    if (output_dir / "best_model").exists():
        print_success(f"Best model saved to: {output_dir / 'best_model'}")
        print(f"\n📊 Best model stats:")
        print(f"   Iteration: {best_iteration}")
        print(f"   F1 Score: {best_f1:.2f}%")
    
    logger.info(f"Model saved to: {output_dir}")
    
    return nlp

def test_model(nlp, test_sentences):
    """Test the trained model with sample sentences"""
    print("\n" + "="*80)
    print("🧪 TESTING THE MODEL WITH SAMPLE SENTENCES")
    print("="*80 + "\n")
    
    for i, text in enumerate(test_sentences, 1):
        doc = nlp(text)
        print(f"{i}. Text: \"{text}\"")
        if doc.ents:
            print("   Entities found:")
            for ent in doc.ents:
                print(f"      [{ent.label_:8}] {ent.text}")
        else:
            print("   ❌ No entities found")
        print()

if __name__ == "__main__":
    print("\n" + "="*80)
    print("🏥 MEDICAL NER MODEL TRAINING WITH METRICS")
    print("="*80)
    
    # Load configuration
    config = load_config()
    
    # Train the model
    nlp = train_ner_model(config)
    
    if nlp:
        # Test with sample sentences
        test_sentences = [
            "i have fever and headache for 3 days",
            "suffering from severe chest pain since yesterday",
            "i have diabetes and high blood pressure",
            "what medicine for mild cough?",
            "i have asthma with acute shortness of breath for 1 week",
            "diagnosed with hypertension and experiencing dizziness",
            "i feel feverish and dizzy",
            "patient has pyrexia and myalgia",
            "i have HTN and DM2",
            "throwing up and tummy ache since morning"
        ]
        
        test_model(nlp, test_sentences)
        
        print("="*80)
        print("✅ ALL DONE!")
        print("="*80)
        model_path = Path(config['paths']['models']['output']) / config['model']['name']
        print(f"\n📁 Model saved in: {model_path}")
        print("\n📖 To use the model:")
        print("   import spacy")
        print(f"   nlp = spacy.load('{model_path}')")
        print("   doc = nlp('your text here')")
        print("   for ent in doc.ents:")
        print("       print(ent.text, ent.label_)")
        print("\n" + "="*80)

