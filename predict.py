#!/usr/bin/env python
"""
Prediction/Inference script for Medical NER Model
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.inference import load_model, extract_entities, find_matching_drugs, process_query
from src.utils import load_config, load_drugs_database, print_success, print_error, print_info

def interactive_mode(nlp, drugs_db):
    """Interactive mode for testing queries"""
    print("\n" + "="*70)
    print("MEDICAL NER - INTERACTIVE MODE")
    print("="*70)
    print("Enter your symptoms/queries (or 'quit' to exit)")
    print("="*70 + "\n")
    
    while True:
        try:
            query = input("Your query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not query:
                continue
            
            process_query(nlp, drugs_db, query)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print_error(f"Error processing query: {str(e)}")

def main():
    """Main prediction function"""
    print("="*70)
    print("MEDICAL NER MODEL - PREDICTION")
    print("="*70)
    print()
    
    try:
        # Load configuration
        config = load_config()
        
        # Load model
        print_info("Loading trained model...")
        model_path = Path(config['paths']['models']['output']) / config['model']['name']
        nlp = load_model(str(model_path))
        
        if nlp is None:
            print_error(f"Model not found at: {model_path}")
            print_info("Please train the model first using: python train.py")
            sys.exit(1)
        
        print_success("Model loaded successfully")
        print()
        
        # Load drugs database
        print_info("Loading drugs database...")
        drugs_db = load_drugs_database(config)
        print_success(f"Loaded {len(drugs_db)} drugs from database")
        print()
        
        # Test with sample queries
        print("="*70)
        print("TESTING WITH SAMPLE QUERIES")
        print("="*70)
        print()
        
        sample_queries = [
            "i have fever and headache for 3 days",
            "suffering from severe chest pain since yesterday",
            "i have diabetes and high blood pressure",
            "what medicine for mild cough?"
        ]
        
        for query in sample_queries:
            process_query(nlp, drugs_db, query)
        
        # Interactive mode
        interactive_mode(nlp, drugs_db)
        
    except Exception as e:
        print_error(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
