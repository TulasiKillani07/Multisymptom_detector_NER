"""
Train Medical NER Model with spaCy
Uses en_core_web_md (medium model)
Combines both training files
"""

import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
from spacy.pipeline import EntityRuler
import random
import json
from pathlib import Path
import time

# ============================================================================
# CONFIGURATION
# ============================================================================

BASE_MODEL = "en_core_web_md"
OUTPUT_DIR = Path("models/medical_ner_model")
ENTITY_LABELS = ["SYMPTOM", "DISEASE", "SEVERITY", "DURATION"]

# Training parameters
N_ITER = 30
DROPOUT = 0.5
BATCH_SIZE_MIN = 4
BATCH_SIZE_MAX = 32
EARLY_STOPPING_PATIENCE = 5

# Data split
TRAIN_RATIO = 0.90
DEV_RATIO = 0.10

# ============================================================================
# LOAD ENTITY RULER PATTERNS
# ============================================================================

def load_entity_ruler_patterns():
    """Load patterns for Entity Ruler"""
    patterns_file = Path("patterns/entity_ruler_patterns.json")
    
    if not patterns_file.exists():
        print("   ⚠️  Entity ruler patterns not found, skipping...")
        return []
    
    with open(patterns_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    patterns = []
    
    # Add disease patterns
    for disease in data.get('diseases', []):
        patterns.append({"label": "DISEASE", "pattern": disease})
    
    # Add symptom patterns
    for symptom in data.get('symptoms', []):
        patterns.append({"label": "SYMPTOM", "pattern": symptom})
    
    # Add severity patterns
    for severity in data.get('severities', []):
        patterns.append({"label": "SEVERITY", "pattern": severity})
    
    # Add duration patterns (exact matches)
    for duration in data.get('durations', []):
        patterns.append({"label": "DURATION", "pattern": duration})
    
    print(f"   ✅ Loaded {len(patterns)} patterns for Entity Ruler")
    print(f"      - Diseases: {len(data.get('diseases', []))}")
    print(f"      - Symptoms: {len(data.get('symptoms', []))}")
    print(f"      - Severities: {len(data.get('severities', []))}")
    print(f"      - Durations: {len(data.get('durations', []))}")
    
    return patterns

# ============================================================================
# LOAD DATA
# ============================================================================

def load_training_data():
    """Load and combine all training files"""
    print("\n📖 Loading training data...")
    
    all_data = []
    
    # Load file 1: final_training_data.json
    file1 = Path("data/training/final_training_data.json")
    if file1.exists():
        with open(file1, 'r', encoding='utf-8') as f:
            data1 = json.load(f)
        print(f"   ✅ Loaded {len(data1)} from {file1.name}")
        all_data.extend(data1)
    
    # Load file 2: natural_language_data.json
    file2 = Path("data/training/natural_language_data.json")
    if file2.exists():
        with open(file2, 'r', encoding='utf-8') as f:
            data2 = json.load(f)
        print(f"   ✅ Loaded {len(data2)} from {file2.name}")
        all_data.extend(data2)
    
    # Load file 3: complex_context_training.json
    file3 = Path("data/training/complex_context_training.json")
    if file3.exists():
        with open(file3, 'r', encoding='utf-8') as f:
            data3 = json.load(f)
        print(f"   ✅ Loaded {len(data3)} from {file3.name}")
        all_data.extend(data3)
    
    # Load file 4: correction_training.json
    file4 = Path("data/training/correction_training.json")
    if file4.exists():
        with open(file4, 'r', encoding='utf-8') as f:
            data4 = json.load(f)
        print(f"   ✅ Loaded {len(data4)} from {file4.name}")
        all_data.extend(data4)
    
    # Load file 5: final_corrections.json
    file5 = Path("data/training/final_corrections.json")
    if file5.exists():
        with open(file5, 'r', encoding='utf-8') as f:
            data5 = json.load(f)
        print(f"   ✅ Loaded {len(data5)} from {file5.name}")
        all_data.extend(data5)
    
    # Load file 6: negative_examples.json (CRITICAL for preventing over-labeling)
    file6 = Path("data/training/negative_examples.json")
    if file6.exists():
        with open(file6, 'r', encoding='utf-8') as f:
            data6 = json.load(f)
        print(f"   ✅ Loaded {len(data6)} from {file6.name}")
        all_data.extend(data6)
    
    # Convert to spaCy format
    training_data = []
    for item in all_data:
        text = item['text']
        entities = [(e[0], e[1], e[2]) for e in item['entities']]
        training_data.append((text, {"entities": entities}))
    
    print(f"\n✅ Total training examples: {len(training_data)}")
    return training_data

# ============================================================================
# SPLIT DATA
# ============================================================================

def split_data(data, train_ratio=0.90, dev_ratio=0.10):
    """Split data into train/dev sets"""
    random.shuffle(data)
    
    total = len(data)
    train_size = int(total * train_ratio)
    
    train_data = data[:train_size]
    dev_data = data[train_size:]
    
    return train_data, dev_data

# ============================================================================
# EVALUATION
# ============================================================================

def evaluate_model(nlp, test_data):
    """Evaluate model and return detailed metrics"""
    from spacy.scorer import Scorer
    
    scorer = Scorer()
    examples = []
    
    for text, annotations in test_data:
        try:
            predicted_doc = nlp(text)
            reference_doc = nlp.make_doc(text)
            example = Example.from_dict(reference_doc, annotations)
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

# ============================================================================
# TRAINING
# ============================================================================

def train_model():
    """Train the NER model"""
    
    print("="*80)
    print("🏥 MEDICAL NER MODEL TRAINING")
    print("="*80)
    
    # Load data
    all_data = load_training_data()
    
    # Split data
    print("\n📊 Splitting data...")
    train_data, dev_data = split_data(all_data, TRAIN_RATIO, DEV_RATIO)
    print(f"   Train: {len(train_data)} ({TRAIN_RATIO*100:.0f}%)")
    print(f"   Dev:   {len(dev_data)} ({DEV_RATIO*100:.0f}%)")
    
    # Load base model
    print(f"\n📦 Loading base model: {BASE_MODEL}")
    try:
        nlp = spacy.load(BASE_MODEL)
        print("   ✅ Base model loaded")
    except:
        print(f"   ❌ Could not load {BASE_MODEL}")
        print(f"   Please install: python -m spacy download {BASE_MODEL}")
        return None
    
    # Setup NER (no Entity Ruler during training)
    if "ner" in nlp.pipe_names:
        nlp.remove_pipe("ner")
    ner = nlp.add_pipe("ner", last=True)
    
    # Add labels
    for label in ENTITY_LABELS:
        ner.add_label(label)
    
    print(f"\n🏷️  Entity labels: {ENTITY_LABELS}")
    
    # Initialize
    print("\n🔧 Initializing model...")
    other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
    
    init_examples = []
    for text, annotations in train_data[:100]:
        doc = nlp.make_doc(text)
        try:
            example = Example.from_dict(doc, annotations)
            init_examples.append(example)
        except:
            continue
    
    with nlp.disable_pipes(*other_pipes):
        nlp.initialize(lambda: init_examples)
    
    print(f"   ✅ Initialized with {len(init_examples)} examples")
    
    # Training
    print("\n" + "="*80)
    print("🚀 STARTING TRAINING")
    print("="*80)
    print(f"\nConfiguration:")
    print(f"   Iterations: {N_ITER}")
    print(f"   Dropout: {DROPOUT}")
    print(f"   Batch size: {BATCH_SIZE_MIN}-{BATCH_SIZE_MAX}")
    print(f"   Early stopping: patience={EARLY_STOPPING_PATIENCE}")
    print("\n" + "="*80)
    
    best_f1 = 0.0
    best_iteration = 0
    patience_counter = 0
    start_time = time.time()
    
    with nlp.disable_pipes(*other_pipes):
        optimizer = nlp.create_optimizer()
        
        for iteration in range(N_ITER):
            random.shuffle(train_data)
            losses = {}
            
            # Batch training
            batches = minibatch(train_data, size=compounding(BATCH_SIZE_MIN, BATCH_SIZE_MAX, 1.001))
            
            for batch in batches:
                examples = []
                for text, annotations in batch:
                    doc = nlp.make_doc(text)
                    try:
                        example = Example.from_dict(doc, annotations)
                        examples.append(example)
                    except:
                        continue
                
                if examples:
                    nlp.update(examples, drop=DROPOUT, losses=losses, sgd=optimizer)
            
            # Evaluate every 5 iterations
            if (iteration + 1) % 5 == 0 or iteration == 0:
                metrics = evaluate_model(nlp, dev_data)
                
                elapsed = time.time() - start_time
                avg_time = elapsed / (iteration + 1)
                eta = avg_time * (N_ITER - iteration - 1)
                
                print(f"\n{'='*80}")
                print(f"📊 ITERATION {iteration + 1}/{N_ITER}")
                print(f"{'='*80}")
                print(f"\n📉 Loss: {losses.get('ner', 0):.4f}")
                
                print(f"\n📈 Overall Metrics:")
                print(f"   Precision: {metrics['precision']:6.2f}%")
                print(f"   Recall:    {metrics['recall']:6.2f}%")
                print(f"   F1 Score:  {metrics['f1']:6.2f}%")
                
                # Per-entity metrics
                if metrics['per_entity']:
                    print(f"\n📊 Per-Entity Metrics:")
                    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
                        if entity_type in metrics['per_entity']:
                            em = metrics['per_entity'][entity_type]
                            print(f"\n   {entity_type}:")
                            print(f"      Precision: {em['precision']:6.2f}%")
                            print(f"      Recall:    {em['recall']:6.2f}%")
                            print(f"      F1 Score:  {em['f1']:6.2f}%")
                
                print(f"\n⏱️  Time:")
                print(f"   Elapsed: {elapsed:6.1f}s")
                print(f"   ETA:     {eta:6.1f}s ({eta/60:5.1f} min)")
                
                # Early stopping
                if metrics['f1'] > best_f1:
                    best_f1 = metrics['f1']
                    best_iteration = iteration + 1
                    patience_counter = 0
                    print(f"\n🎯 NEW BEST F1: {best_f1:.2f}%")
                    
                    # Save best model
                    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
                    nlp.to_disk(OUTPUT_DIR)
                    print(f"   ✅ Model saved")
                else:
                    patience_counter += 1
                    print(f"\n⏳ No improvement ({patience_counter}/{EARLY_STOPPING_PATIENCE})")
                    print(f"   Best F1: {best_f1:.2f}% at iteration {best_iteration}")
                    
                    if patience_counter >= EARLY_STOPPING_PATIENCE:
                        print(f"\n{'='*80}")
                        print(f"🛑 EARLY STOPPING TRIGGERED")
                        print(f"{'='*80}")
                        print(f"   Best F1: {best_f1:.2f}% at iteration {best_iteration}")
                        break
                
                print(f"{'='*80}")
            else:
                print(f"Iteration {iteration + 1}/{N_ITER} - Loss: {losses.get('ner', 0):.4f}")
    
    total_time = time.time() - start_time
    
    # Final summary
    print("\n" + "="*80)
    print("📊 TRAINING SUMMARY")
    print("="*80)
    
    print(f"\n📋 Final Metrics (on dev set):")
    final_metrics = evaluate_model(nlp, dev_data)
    
    print(f"\n📈 Overall Performance:")
    print(f"   Precision: {final_metrics['precision']:6.2f}%")
    print(f"   Recall:    {final_metrics['recall']:6.2f}%")
    print(f"   F1 Score:  {final_metrics['f1']:6.2f}%")
    
    # Per-entity metrics
    if final_metrics['per_entity']:
        print(f"\n📊 Per-Entity Performance:")
        for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
            if entity_type in final_metrics['per_entity']:
                em = final_metrics['per_entity'][entity_type]
                print(f"\n   {entity_type}:")
                print(f"      Precision: {em['precision']:6.2f}%")
                print(f"      Recall:    {em['recall']:6.2f}%")
                print(f"      F1 Score:  {em['f1']:6.2f}%")
    
    print(f"\n⏱️  Training Time:")
    print(f"   Total:      {total_time:6.1f}s ({total_time/60:5.1f} min)")
    print(f"   Best F1:    {best_f1:6.2f}% (iteration {best_iteration})")
    print(f"   Final F1:   {final_metrics['f1']:6.2f}%")
    
    print("\n" + "="*80)
    print("✅ TRAINING COMPLETE!")
    print("="*80)
    print(f"\n📁 Model saved to: {OUTPUT_DIR}")
    
    return nlp

# ============================================================================
# TEST MODEL
# ============================================================================

def test_model(nlp):
    """Test model with sample sentences"""
    print("\n" + "="*80)
    print("🧪 TESTING MODEL")
    print("="*80)
    
    test_sentences = [
        "i have fever and headache for 3 days",
        "severe chest pain since yesterday",
        "my stomach pain is really bad",
        "why am i getting dizziness",
        "i have diabetes with fatigue",
        "trouble breathing since morning",
        "what causes nausea",
        "mild cough for a week",
    ]
    
    for i, text in enumerate(test_sentences, 1):
        doc = nlp(text)
        print(f"\n{i}. \"{text}\"")
        if doc.ents:
            for ent in doc.ents:
                print(f"   [{ent.label_:8}] {ent.text}")
        else:
            print("   ❌ No entities found")

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("🏥 MEDICAL NER MODEL TRAINING")
    print("="*80)
    
    # Train
    nlp = train_model()
    
    if nlp:
        # Test
        test_model(nlp)
        
        print("\n" + "="*80)
        print("✅ ALL DONE!")
        print("="*80)
        print(f"\n📁 Model location: {OUTPUT_DIR}")
        print("\n📖 To use the model:")
        print("   import spacy")
        print(f"   nlp = spacy.load('{OUTPUT_DIR}')")
        print("   doc = nlp('your text here')")
        print("   for ent in doc.ents:")
        print("       print(ent.text, ent.label_)")
