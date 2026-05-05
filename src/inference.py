"""
Inference script for medical NER model
Extracts SYMPTOM, DISEASE, SEVERITY, DURATION from user queries
"""

import spacy
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.utils import print_success, print_error, print_info

def load_model(model_path="models/medical_ner_model"):
    """Load the trained NER model"""
    try:
        nlp = spacy.load(model_path)
        return nlp
    except:
        return None

def extract_entities(nlp, text):
    """Extract entities from text"""
    doc = nlp(text)
    
    entities = {
        "SYMPTOM": [],
        "DISEASE": [],
        "SEVERITY": [],
        "DURATION": []
    }
    
    for ent in doc.ents:
        if ent.label_ in entities:
            entities[ent.label_].append(ent.text)
    
    return entities

def find_matching_drugs(entities, drugs_db):
    """Find drugs that match the extracted symptoms/diseases"""
    matching_drugs = []
    
    symptoms = [s.lower() for s in entities["SYMPTOM"]]
    diseases = [d.lower() for d in entities["DISEASE"]]
    
    for drug in drugs_db:
        drug_symptoms = [s.strip().lower() for s in drug.get('symptoms', '').split(',')]
        drug_indications = [i.strip().lower() for i in drug.get('indications', '').split(',')]
        
        # Check if any symptom matches
        symptom_match = any(symptom in ' '.join(drug_symptoms) for symptom in symptoms)
        
        # Check if any disease matches
        disease_match = any(disease in ' '.join(drug_indications) for disease in diseases)
        
        if symptom_match or disease_match:
            matching_drugs.append({
                "drug_name": drug['drug_name'],
                "brand_name": drug['brand_name'],
                "drug_class": drug['drug_class'],
                "symptoms": drug['symptoms'],
                "indications": drug['indications'],
                "dosage_form": drug['dosage_form']
            })
    
    return matching_drugs

def process_query(nlp, drugs_db, query):
    """Process a user query and return results"""
    print("="*70)
    print(f"Query: {query}")
    print("="*70)
    
    # Extract entities
    entities = extract_entities(nlp, query)
    
    print("\n📋 Extracted Entities:")
    for entity_type, values in entities.items():
        if values:
            print(f"  {entity_type:12} : {', '.join(values)}")
    
    # Find matching drugs
    matching_drugs = find_matching_drugs(entities, drugs_db)
    
    print(f"\n💊 Found {len(matching_drugs)} matching drugs:")
    
    if matching_drugs:
        for i, drug in enumerate(matching_drugs[:5], 1):  # Show top 5
            print(f"\n{i}. {drug['drug_name']} ({drug['brand_name']})")
            print(f"   Class: {drug['drug_class']}")
            print(f"   Form: {drug['dosage_form']}")
            symptoms_preview = drug['symptoms'][:80] + "..." if len(drug['symptoms']) > 80 else drug['symptoms']
            print(f"   For: {symptoms_preview}")
    else:
        print("  No matching drugs found in database")
    
    print("\n" + "="*70 + "\n")
    
    return entities, matching_drugs
