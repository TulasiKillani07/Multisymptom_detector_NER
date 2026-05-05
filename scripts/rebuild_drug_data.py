"""
CRITICAL FIX: Rebuild drug_data.json with proper symptoms extraction
- Extract symptoms from side_effects
- Normalize all terms (lowercase, singular)
- Create clean symptom and indication lists
"""

import json
import re
from pathlib import Path

# Common symptoms that appear in side effects
SYMPTOM_KEYWORDS = {
    'pain', 'ache', 'headache', 'nausea', 'vomiting', 'diarrhea', 'constipation',
    'dizziness', 'drowsiness', 'fatigue', 'weakness', 'fever', 'chills',
    'rash', 'itching', 'swelling', 'inflammation', 'bleeding', 'bruising',
    'cough', 'wheezing', 'shortness of breath', 'chest pain', 'abdominal pain',
    'back pain', 'joint pain', 'muscle pain', 'neck pain', 'bone pain',
    'insomnia', 'anxiety', 'confusion', 'tremor', 'seizure',
    'dry mouth', 'blurred vision', 'tinnitus', 'vertigo',
    'urinary retention', 'urinary pain', 'frequency',
    'sweating', 'flushing', 'palpitations', 'tachycardia', 'bradycardia',
    'hypotension', 'hypertension', 'edema', 'peripheral edema',
    'gi upset', 'dyspepsia', 'heartburn', 'bloating',
    'anorexia', 'weight loss', 'weight gain', 'cachexia',
    'memory loss', 'cognitive impairment', 'sedation',
    'restlessness', 'agitation', 'irritability',
    'mouth sores', 'oral candidiasis', 'stomatitis',
    'photosensitivity', 'pruritus', 'urticaria',
    'myalgia', 'arthralgia', 'myopathy',
    'neuropathy', 'neuropathic pain', 'paresthesia',
    'gum pain', 'toothache', 'dental pain',
    'cluster headache', 'migraine', 'tension headache',
    'body aches', 'musculoskeletal pain'
}

# NOT symptoms (these are diseases/conditions)
NOT_SYMPTOMS = {
    'diabetes', 'hypertension', 'asthma', 'copd', 'pneumonia',
    'infection', 'sepsis', 'meningitis', 'hepatitis', 'nephritis',
    'anemia', 'thrombocytopenia', 'neutropenia', 'leukopenia',
    'arrhythmia', 'fibrillation', 'tachycardia', 'bradycardia',
    'heart failure', 'myocardial infarction', 'stroke',
    'renal failure', 'hepatic failure', 'respiratory failure',
    'syndrome', 'disease', 'disorder', 'condition'
}

def extract_symptoms_from_side_effects(side_effects_text):
    """Extract symptoms from side effects text"""
    if not side_effects_text:
        return set()
    
    text = side_effects_text.lower()
    symptoms = set()
    
    # Look for symptom keywords
    for symptom in SYMPTOM_KEYWORDS:
        if symptom in text:
            # Check it's not part of a disease name
            is_disease = any(disease in text[max(0, text.index(symptom)-20):text.index(symptom)+len(symptom)+20] 
                           for disease in NOT_SYMPTOMS)
            if not is_disease:
                symptoms.add(symptom)
    
    return symptoms

def normalize_term(term):
    """Normalize a term (lowercase, trim)"""
    return term.strip().lower()

def extract_terms(text):
    """Extract terms from comma-separated text"""
    if not text:
        return []
    
    terms = [normalize_term(t) for t in text.split(',')]
    return [t for t in terms if t and len(t) > 2]

def rebuild_drug_data():
    """Rebuild drug_data.json with proper symptoms"""
    print("="*80)
    print("REBUILDING DRUG DATA WITH PROPER SYMPTOMS")
    print("="*80)
    
    # Load current data
    with open('data/raw/drug_data.json', 'r', encoding='utf-8') as f:
        drugs = json.load(f)
    
    print(f"\nProcessing {len(drugs)} drugs...")
    
    rebuilt_drugs = []
    total_symptoms_extracted = 0
    
    for drug in drugs:
        drug_name = drug['drug_name']
        
        # Get existing symptoms
        existing_symptoms = set(extract_terms(drug.get('symptoms', '')))
        
        # Extract from side effects
        side_effects = drug.get('side_effects', '')
        extracted_symptoms = extract_symptoms_from_side_effects(side_effects)
        
        # Combine
        all_symptoms = existing_symptoms | extracted_symptoms
        
        # Get indications
        indications = extract_terms(drug.get('indications', ''))
        
        # Remove any symptoms that are actually diseases
        symptoms_clean = [s for s in all_symptoms if s not in NOT_SYMPTOMS]
        
        # Remove duplicates and sort
        symptoms_clean = sorted(set(symptoms_clean))
        indications_clean = sorted(set(indications))
        
        if extracted_symptoms:
            total_symptoms_extracted += len(extracted_symptoms)
        
        # Rebuild drug entry
        rebuilt_drug = {
            'drug_name': drug_name,
            'brand_name': drug.get('brand_name', ''),
            'drug_class': drug.get('drug_class', ''),
            'manufacturer': drug.get('manufacturer', ''),
            'symptoms': ', '.join(symptoms_clean),
            'indications': ', '.join(indications_clean),
            'side_effects': side_effects,
            'mechanism_of_action': drug.get('mechanism_of_action', ''),
            'dosage_strength': drug.get('dosage_strength', ''),
            'dosage_form': drug.get('dosage_form', ''),
            'route': drug.get('route', '')
        }
        
        rebuilt_drugs.append(rebuilt_drug)
    
    # Save rebuilt data
    output_path = Path('data/raw/drug_data.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(rebuilt_drugs, f, indent=2, ensure_ascii=False)
    
    # Statistics
    drugs_with_symptoms = sum(1 for d in rebuilt_drugs if d['symptoms'])
    drugs_with_indications = sum(1 for d in rebuilt_drugs if d['indications'])
    
    # Extract unique symptoms and indications
    all_symptoms = set()
    all_indications = set()
    
    for drug in rebuilt_drugs:
        all_symptoms.update(extract_terms(drug['symptoms']))
        all_indications.update(extract_terms(drug['indications']))
    
    print("\n" + "="*80)
    print("RESULTS")
    print("="*80)
    print(f"Total drugs: {len(rebuilt_drugs)}")
    print(f"Drugs with symptoms: {drugs_with_symptoms} ({drugs_with_symptoms/len(rebuilt_drugs)*100:.1f}%)")
    print(f"Drugs with indications: {drugs_with_indications} ({drugs_with_indications/len(rebuilt_drugs)*100:.1f}%)")
    print(f"\nUnique symptoms: {len(all_symptoms)}")
    print(f"Unique indications: {len(all_indications)}")
    print(f"Symptoms extracted from side_effects: {total_symptoms_extracted}")
    
    print("\n✅ Drug data rebuilt successfully!")
    print(f"Saved to: {output_path}")
    print("="*80)
    
    # Show examples
    print("\nExamples of rebuilt entries:")
    for drug in rebuilt_drugs[:3]:
        print(f"\n{drug['drug_name']}:")
        print(f"  Symptoms: {drug['symptoms'][:100]}...")
        print(f"  Indications: {drug['indications'][:100]}...")

if __name__ == "__main__":
    rebuild_drug_data()
