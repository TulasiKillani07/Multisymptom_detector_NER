"""
Train a custom spaCy NER model for medical entity extraction
Entities: SYMPTOM, DISEASE, SEVERITY, DURATION
"""

import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
import random
from pathlib import Path
import sys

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

def train_ner_model(config=None):
    """Train the NER model"""
    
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
    training_data = load_training_data(config)
    print_success(f"Loaded {len(training_data)} training examples")
    
    # Load the base model
    print_info(f"Loading base model: {base_model}")
    try:
        nlp = spacy.load(base_model)
        print_success("Base model loaded successfully")
    except:
        print_error(f"Could not load {base_model}")
        print_info("Please install it using: python -m spacy download en_core_web_md")
        return None
    
    # Get the NER component
    if "ner" not in nlp.pipe_names:
        ner = nlp.add_pipe("ner")
    else:
        ner = nlp.get_pipe("ner")
    
    # Add labels to NER
    labels = model_config['labels']
    for label in labels:
        ner.add_label(label)
    
    print_info(f"Entity labels: {labels}")
    
    # Disable other pipes during training
    other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
    
    # Training
    print_info(f"Starting training for {n_iter} iterations...")
    print_info("This may take several minutes...\n")
    
    with nlp.disable_pipes(*other_pipes):
        optimizer = nlp.resume_training()
        
        for iteration in range(n_iter):
            random.shuffle(training_data)
            losses = {}
            
            # Batch the training data
            batches = minibatch(training_data, size=compounding(4.0, 32.0, 1.001))
            
            for batch in batches:
                examples = []
                for text, annotations in batch:
                    doc = nlp.make_doc(text)
                    example = Example.from_dict(doc, annotations)
                    examples.append(example)
                
                nlp.update(examples, drop=dropout, losses=losses)
            
            # Print progress every 5 iterations
            if (iteration + 1) % 5 == 0:
                logger.info(f"Iteration {iteration + 1}/{n_iter} - Loss: {losses['ner']:.4f}")
                print(f"Iteration {iteration + 1}/{n_iter} - Loss: {losses['ner']:.4f}")
    
    print_success("Training completed!")
    
    # Save the model
    nlp.to_disk(output_dir)
    print_success(f"Model saved to: {output_dir}")
    logger.info(f"Model saved to: {output_dir}")
    
    return nlp

def test_model(nlp, test_sentences):
    """Test the trained model with sample sentences"""
    print("\n" + "="*60)
    print("🧪 TESTING THE MODEL")
    print("="*60 + "\n")
    
    for text in test_sentences:
        doc = nlp(text)
        print(f"Text: {text}")
        if doc.ents:
            print("Entities found:")
            for ent in doc.ents:
                print(f"  - {ent.text:20} → {ent.label_}")
        else:
            print("  No entities found")
        print()

if __name__ == "__main__":
    print("="*70)
    print("MEDICAL NER MODEL TRAINING")
    print("="*70)
    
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
            "diagnosed with hypertension and experiencing dizziness"
        ]
        
        test_model(nlp, test_sentences)
        
        print("="*70)
        print_success("TRAINING COMPLETE!")
        print("="*70)
        model_path = Path(config['paths']['models']['output']) / config['model']['name']
        print(f"\nYour model is saved in: {model_path}")
        print("\nTo use the model:")
        print("  import spacy")
        print(f"  nlp = spacy.load('{model_path}')")
        print("  doc = nlp('your text here')")
        print("  for ent in doc.ents:")
        print("      print(ent.text, ent.label_)")
