"""
COMPREHENSIVE DRUG DATA FIX
Fixes all structural and normalization issues in drug_data.json
"""

import json
from pathlib import Path
from collections import defaultdict

# ============================================================================
# NORMALIZATION MAPPINGS
# ============================================================================

# Disease normalization (canonical form)
DISEASE_NORMALIZATION = {
    "high blood pressure": "hypertension",
    "high cholesterol": "hypercholesterolemia",
    "high uric acid": "hyperuricemia",
    "bone loss": "osteoporosis",
    "gi infections": "gastrointestinal infection",
    "autoimmune disease": "autoimmune disorder",
    "bacterial infections": "bacterial infection",
    "skin infections": "skin infection",
    "ear infection": "otitis",
    "eye infection": "conjunctivitis",
    "tooth infection": "dental infection",
    "lung": "pneumonia",
    "nose": "rhinitis",
    "throat": "pharyngitis",
    "skin": "dermatitis",
    "copd exacerbation": "copd",
    "acute asthma": "asthma",
    "acute bronchospasm": "bronchospasm",
    "uncomplicated plasmodium falciparum malaria": "malaria",
    "community-acquired pneumonia": "pneumonia",
    "systemic lupus erythematosus": "lupus",
    "lupus nephritis": "lupus",
    "rheumatoid arthritis": "arthritis",
    "osteoarthritis": "arthritis",
    "type 2 diabetes": "diabetes",
    "dm2": "diabetes",
    "htn": "hypertension",
    "dvt": "deep vein thrombosis",
    "uti": "urinary tract infection",
    "ibd": "inflammatory bowel disease",
    "ckd": "chronic kidney disease",
    "copd": "chronic obstructive pulmonary disease",
    "mac": "mycobacterium avium complex",
    "stis": "sexually transmitted infection",
    "post-mi": "myocardial infarction",
    "post-mi lv dysfunction": "myocardial infarction",
    "paget disease": "paget's disease",
    "graves disease": "graves' disease",
    "parkinson disease": "parkinson's disease",
    "alzheimer disease": "alzheimer's disease",
}

# Symptom expansion (generic → specific)
SYMPTOM_EXPANSION = {
    "ache": ["headache", "body ache", "muscle ache"],
    "pain": ["abdominal pain", "chest pain", "joint pain", "muscle pain", "back pain"],
}

# Remove these generic/unclear symptoms
REMOVE_SYMPTOMS = {
    "gi upset",  # Too generic
}

# Borderline terms classification
BORDERLINE_CLASSIFICATION = {
    # These are SYMPTOMS (what patient feels/experiences)
    "edema": "SYMPTOM",
    "peripheral edema": "SYMPTOM",
    "bronchospasm": "SYMPTOM",
    "inflammation": "SYMPTOM",
    "bleeding": "SYMPTOM",
    "constipation": "SYMPTOM",
    "diarrhea": "SYMPTOM",
    "nausea": "SYMPTOM",
    "vomiting": "SYMPTOM",
    "rash": "SYMPTOM",
    "itching": "SYMPTOM",
    "pruritus": "SYMPTOM",
    "drowsiness": "SYMPTOM",
    "sedation": "SYMPTOM",
    "dizziness": "SYMPTOM",
    "headache": "SYMPTOM",
    "fever": "SYMPTOM",
    "chills": "SYMPTOM",
    "fatigue": "SYMPTOM",
    "weakness": "SYMPTOM",
    "insomnia": "SYMPTOM",
    "anxiety": "SYMPTOM",
    "photosensitivity": "SYMPTOM",
    "dry mouth": "SYMPTOM",
    "blurred vision": "SYMPTOM",
    "urinary retention": "SYMPTOM",
    "oral candidiasis": "SYMPTOM",
    "flushing": "SYMPTOM",
    "tremor": "SYMPTOM",
    "bradycardia": "SYMPTOM",
    "tachycardia": "SYMPTOM",
    "hypotension": "SYMPTOM",
    "hypokalemia": "SYMPTOM",
    "paresthesia": "SYMPTOM",
    "myopathy": "SYMPTOM",
    "arthralgia": "SYMPTOM",
    "toothache": "SYMPTOM",
    "gum pain": "SYMPTOM",
    "swelling": "SYMPTOM",
    "cognitive impairment": "SYMPTOM",
    "neuropathic pain": "SYMPTOM",
    "seizure": "SYMPTOM",
    "abdominal pain": "SYMPTOM",
    "chest pain": "SYMPTOM",
    "joint pain": "SYMPTOM",
    "muscle pain": "SYMPTOM",
    "back pain": "SYMPTOM",
    "body ache": "SYMPTOM",
    "muscle ache": "SYMPTOM",
    
    # These are DISEASES (diagnosed conditions)
    "cluster headache": "DISEASE",
    "asthma": "DISEASE",
    "copd": "DISEASE",
    "diabetes": "DISEASE",
    "hypertension": "DISEASE",
    "epilepsy": "DISEASE",
    "glaucoma": "DISEASE",
    "pneumonia": "DISEASE",
    "malaria": "DISEASE",
    "arthritis": "DISEASE",
    "gout": "DISEASE",
    "lupus": "DISEASE",
    "migraine": "DISEASE",
}

# ============================================================================
# PROCESSING FUNCTIONS
# ============================================================================

def parse_field(value):
    """Convert string field to list"""
    if isinstance(value, list):
        return value
    if not value or value.strip() == "":
        return []
    # Split by comma and clean
    items = [item.strip().lower() for item in value.split(",")]
    return [item for item in items if item]

def normalize_disease(disease):
    """Normalize disease name to canonical form"""
    disease = disease.lower().strip()
    return DISEASE_NORMALIZATION.get(disease, disease)

def expand_symptom(symptom):
    """Expand generic symptoms to specific ones"""
    symptom = symptom.lower().strip()
    if symptom in SYMPTOM_EXPANSION:
        return SYMPTOM_EXPANSION[symptom]
    return [symptom]

def clean_symptoms(symptoms_list):
    """Clean and expand symptoms"""
    cleaned = []
    for symptom in symptoms_list:
        symptom = symptom.lower().strip()
        
        # Skip if in remove list
        if symptom in REMOVE_SYMPTOMS:
            continue
        
        # Expand if generic
        if symptom in SYMPTOM_EXPANSION:
            cleaned.extend(SYMPTOM_EXPANSION[symptom])
        else:
            cleaned.append(symptom)
    
    # Remove duplicates while preserving order
    seen = set()
    result = []
    for s in cleaned:
        if s not in seen:
            seen.add(s)
            result.append(s)
    
    return result

def clean_diseases(diseases_list):
    """Normalize and deduplicate diseases"""
    normalized = [normalize_disease(d) for d in diseases_list]
    
    # Remove duplicates while preserving order
    seen = set()
    result = []
    for d in normalized:
        if d not in seen:
            seen.add(d)
            result.append(d)
    
    return result

def process_drug_data(input_file, output_file):
    """Process and fix drug data"""
    print("="*80)
    print("🔧 COMPREHENSIVE DRUG DATA FIX")
    print("="*80)
    
    # Load data
    print(f"\n📖 Loading: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        drugs = json.load(f)
    
    print(f"✅ Loaded {len(drugs)} drugs")
    
    # Statistics
    stats = {
        'total_drugs': len(drugs),
        'empty_symptoms_before': 0,
        'empty_indications_before': 0,
        'empty_symptoms_after': 0,
        'empty_indications_after': 0,
        'symptoms_expanded': 0,
        'diseases_normalized': 0,
    }
    
    # Process each drug
    print("\n🔄 Processing drugs...")
    processed_drugs = []
    
    for drug in drugs:
        # Parse fields
        symptoms = parse_field(drug.get('symptoms', ''))
        indications = parse_field(drug.get('indications', ''))
        
        # Track empty fields before
        if not symptoms:
            stats['empty_symptoms_before'] += 1
        if not indications:
            stats['empty_indications_before'] += 1
        
        # Clean symptoms
        symptoms_before = len(symptoms)
        symptoms = clean_symptoms(symptoms)
        symptoms_after = len(symptoms)
        if symptoms_after > symptoms_before:
            stats['symptoms_expanded'] += 1
        
        # Clean diseases
        indications_before = len(indications)
        indications = clean_diseases(indications)
        indications_after = len(indications)
        if indications_after != indications_before:
            stats['diseases_normalized'] += 1
        
        # Track empty fields after
        if not symptoms:
            stats['empty_symptoms_after'] += 1
        if not indications:
            stats['empty_indications_after'] += 1
        
        # Update drug
        drug['symptoms'] = symptoms
        drug['indications'] = indications
        
        processed_drugs.append(drug)
    
    # Save
    print(f"\n💾 Saving to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(processed_drugs, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(processed_drugs)} drugs")
    
    # Print statistics
    print("\n" + "="*80)
    print("📊 STATISTICS")
    print("="*80)
    print(f"\nTotal drugs: {stats['total_drugs']}")
    print(f"\nEmpty symptoms:")
    print(f"   Before: {stats['empty_symptoms_before']} ({stats['empty_symptoms_before']/stats['total_drugs']*100:.1f}%)")
    print(f"   After:  {stats['empty_symptoms_after']} ({stats['empty_symptoms_after']/stats['total_drugs']*100:.1f}%)")
    print(f"\nEmpty indications:")
    print(f"   Before: {stats['empty_indications_before']} ({stats['empty_indications_before']/stats['total_drugs']*100:.1f}%)")
    print(f"   After:  {stats['empty_indications_after']} ({stats['empty_indications_after']/stats['total_drugs']*100:.1f}%)")
    print(f"\nDrugs with symptoms expanded: {stats['symptoms_expanded']}")
    print(f"Drugs with diseases normalized: {stats['diseases_normalized']}")
    
    # Collect unique symptoms and diseases
    all_symptoms = set()
    all_diseases = set()
    
    for drug in processed_drugs:
        all_symptoms.update(drug['symptoms'])
        all_diseases.update(drug['indications'])
    
    print(f"\n📋 Unique entities:")
    print(f"   Symptoms:  {len(all_symptoms)}")
    print(f"   Diseases:  {len(all_diseases)}")
    
    # Save mappings
    mappings = {
        'symptoms': sorted(all_symptoms),
        'diseases': sorted(all_diseases),
        'symptom_classification': {s: 'SYMPTOM' for s in all_symptoms},
        'disease_classification': {d: 'DISEASE' for d in all_diseases},
    }
    
    # Add borderline classifications
    for term, classification in BORDERLINE_CLASSIFICATION.items():
        if classification == 'SYMPTOM' and term in all_symptoms:
            mappings['symptom_classification'][term] = 'SYMPTOM'
        elif classification == 'DISEASE' and term in all_diseases:
            mappings['disease_classification'][term] = 'DISEASE'
    
    mappings_file = Path(input_file).parent / 'entity_mappings.json'
    print(f"\n💾 Saving entity mappings to: {mappings_file}")
    with open(mappings_file, 'w', encoding='utf-8') as f:
        json.dump(mappings, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*80)
    print("✅ DRUG DATA FIX COMPLETE!")
    print("="*80)
    
    return processed_drugs, mappings

if __name__ == "__main__":
    input_file = Path("data/raw/drug_data.json")
    output_file = Path("data/raw/drug_data_fixed.json")
    
    # Backup original
    backup_file = Path("data/raw/drug_data_before_structure_fix.json")
    print(f"\n📦 Creating backup: {backup_file}")
    import shutil
    shutil.copy(input_file, backup_file)
    
    # Process
    drugs, mappings = process_drug_data(input_file, output_file)
    
    print(f"\n📁 Files created:")
    print(f"   ✅ {output_file}")
    print(f"   ✅ {output_file.parent / 'entity_mappings.json'}")
    print(f"   ✅ {backup_file}")
    
    print("\n🎯 Next steps:")
    print("   1. Review drug_data_fixed.json")
    print("   2. Review entity_mappings.json")
    print("   3. If satisfied, replace drug_data.json:")
    print(f"      move {output_file} {input_file}")
    print("   4. Regenerate ALL training data with new mappings")
