"""
FINAL DRUG DATA NORMALIZATION
Strategy: USER LANGUAGE (Chatbot-Optimized)
- Accept user-style inputs
- Normalize internally
- Strict SYMPTOM vs DISEASE separation
- Structure all fields
"""

import json
from pathlib import Path
from collections import defaultdict

# ============================================================================
# NORMALIZATION RULES
# ============================================================================

# Disease normalization (canonical form)
DISEASE_CANONICAL = {
    # Abbreviations
    "copd": "chronic obstructive pulmonary disease",
    "htn": "hypertension",
    "dm2": "diabetes",
    "dvt": "deep vein thrombosis",
    "uti": "urinary tract infection",
    "ibd": "inflammatory bowel disease",
    "ckd": "chronic kidney disease",
    "mac": "mycobacterium avium complex",
    "stis": "sexually transmitted infection",
    "acs": "acute coronary syndrome",
    "all": "acute lymphoblastic leukemia",
    "adhd": "attention deficit hyperactivity disorder",
    
    # Synonyms
    "high blood pressure": "hypertension",
    "high cholesterol": "hypercholesterolemia",
    "high uric acid": "hyperuricemia",
    "bone loss": "osteoporosis",
    
    # Specific → General (for consistency)
    "copd exacerbation": "chronic obstructive pulmonary disease",
    "acute asthma": "asthma",
    "acute bronchospasm": "asthma",
    "community-acquired pneumonia": "pneumonia",
    "uncomplicated plasmodium falciparum malaria": "malaria",
    "systemic lupus erythematosus": "lupus",
    "lupus nephritis": "lupus",
    "type 2 diabetes": "diabetes",
    "post-mi": "myocardial infarction",
    "post-mi lv dysfunction": "myocardial infarction",
    
    # Organ → Condition
    "lung": "pneumonia",
    "nose": "rhinitis",
    "throat": "pharyngitis",
    "skin": "dermatitis",
    "ear": "otitis",
    "eye": "conjunctivitis",
    
    # Generic → Specific
    "bacterial infections": "bacterial infection",
    "skin infections": "skin infection",
    "gi infections": "gastrointestinal infection",
    "autoimmune disease": "autoimmune disorder",
    
    # Possessive forms
    "paget disease": "paget's disease",
    "graves disease": "graves' disease",
    "parkinson disease": "parkinson's disease",
    "alzheimer disease": "alzheimer's disease",
    "crohn disease": "crohn's disease",
}

# Symptom normalization (user language → standard)
SYMPTOM_CANONICAL = {
    # Standardize similar terms
    "body ache": "muscle pain",
    "body aches": "muscle pain",
    "muscle ache": "muscle pain",
    "ache": "pain",  # Generic, will be expanded in context
    
    # Medical → User language
    "pruritus": "itching",
    "myalgia": "muscle pain",
    "arthralgia": "joint pain",
    "pyrexia": "fever",
    "dyspnea": "shortness of breath",
    "emesis": "vomiting",
    
    # Abbreviations
    "gi upset": "stomach upset",
}

# CRITICAL: Reclassify misplaced terms
# These are in "symptoms" but should be DISEASES
SYMPTOM_TO_DISEASE = {
    "anxiety": "anxiety disorder",
    "insomnia": "insomnia disorder",
    "cluster headache": "cluster headache",
}

# These are in "symptoms" but are SIDE EFFECTS (remove from symptoms)
REMOVE_FROM_SYMPTOMS = {
    "sedation",
    "cognitive impairment",
    "urinary retention",
    "oral candidiasis",
    "bradycardia",
    "tachycardia",
    "hypotension",
    "hypokalemia",
    "myopathy",
    "photosensitivity",
    "renal impairment",
    "neurotoxicity",
    "hepatotoxicity",
    "nephrotoxicity",
    "cardiotoxicity",
    "ototoxicity",
    "myelosuppression",
    "bone marrow suppression",
}

# Generic symptoms to expand based on context
GENERIC_SYMPTOMS = {
    "pain": ["abdominal pain", "chest pain", "joint pain", "muscle pain", "back pain", "neck pain"],
    "ache": ["headache", "muscle pain", "joint pain"],
}

# Merge duplicate drugs
DRUG_MERGES = {
    "Amoxicillin (Dental)": "Amoxicillin",
}

# ============================================================================
# PROCESSING FUNCTIONS
# ============================================================================

def normalize_term(term, mapping):
    """Normalize a term using mapping"""
    term = term.lower().strip()
    return mapping.get(term, term)

def clean_symptoms(symptoms_list):
    """Clean symptoms: remove side effects, normalize, deduplicate"""
    cleaned = []
    
    for symptom in symptoms_list:
        symptom = symptom.lower().strip()
        
        # Skip if it's a side effect
        if symptom in REMOVE_FROM_SYMPTOMS:
            continue
        
        # Skip if it should be a disease
        if symptom in SYMPTOM_TO_DISEASE:
            continue
        
        # Normalize
        symptom = normalize_term(symptom, SYMPTOM_CANONICAL)
        
        # Skip generic "pain" or "ache" without context
        if symptom in ["pain", "ache"]:
            continue
        
        cleaned.append(symptom)
    
    # Deduplicate
    return sorted(list(set(cleaned)))

def clean_diseases(diseases_list):
    """Clean diseases: normalize, deduplicate"""
    cleaned = []
    
    for disease in diseases_list:
        disease = disease.lower().strip()
        
        # Normalize
        disease = normalize_term(disease, DISEASE_CANONICAL)
        
        cleaned.append(disease)
    
    # Deduplicate
    return sorted(list(set(cleaned)))

def parse_side_effects(side_effects_str):
    """Parse side effects string into structured list"""
    if not side_effects_str or side_effects_str.strip() == "":
        return []
    
    # Split by comma
    effects = [e.strip() for e in side_effects_str.split(',')]
    
    # Clean each effect
    cleaned = []
    for effect in effects:
        # Remove parenthetical notes
        effect = effect.split('(')[0].strip()
        
        # Lowercase
        effect = effect.lower()
        
        if effect:
            cleaned.append(effect)
    
    return sorted(list(set(cleaned)))

def merge_duplicate_drugs(drugs):
    """Merge duplicate drug entries"""
    merged = {}
    
    for drug in drugs:
        drug_name = drug['drug_name']
        
        # Check if this should be merged
        if drug_name in DRUG_MERGES:
            target_name = DRUG_MERGES[drug_name]
            
            # Find target drug
            if target_name in merged:
                # Merge symptoms and indications
                merged[target_name]['symptoms'] = sorted(list(set(
                    merged[target_name]['symptoms'] + drug['symptoms']
                )))
                merged[target_name]['indications'] = sorted(list(set(
                    merged[target_name]['indications'] + drug['indications']
                )))
                continue
        
        merged[drug_name] = drug
    
    return list(merged.values())

def process_drug_data(input_file, output_file):
    """Process and normalize drug data"""
    print("="*80)
    print("🔧 FINAL DRUG DATA NORMALIZATION")
    print("="*80)
    print("\n📋 Strategy: USER LANGUAGE (Chatbot-Optimized)")
    print("   ✅ Accept user-style inputs")
    print("   ✅ Normalize internally")
    print("   ✅ Strict SYMPTOM vs DISEASE separation")
    
    # Load data
    print(f"\n📖 Loading: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        drugs = json.load(f)
    
    print(f"✅ Loaded {len(drugs)} drugs")
    
    # Statistics
    stats = {
        'total_drugs_before': len(drugs),
        'symptoms_removed': 0,
        'symptoms_reclassified': 0,
        'diseases_normalized': 0,
        'side_effects_structured': 0,
        'drugs_merged': 0,
    }
    
    # Process each drug
    print("\n🔄 Processing drugs...")
    processed_drugs = []
    
    for drug in drugs:
        # Parse fields (already arrays from previous step)
        symptoms = drug.get('symptoms', [])
        indications = drug.get('indications', [])
        side_effects_str = drug.get('side_effects', '')
        
        # Track original counts
        symptoms_before = len(symptoms)
        indications_before = len(indications)
        
        # Move misclassified symptoms to diseases
        for symptom in list(symptoms):
            if symptom.lower() in SYMPTOM_TO_DISEASE:
                disease = SYMPTOM_TO_DISEASE[symptom.lower()]
                indications.append(disease)
                stats['symptoms_reclassified'] += 1
        
        # Clean symptoms
        symptoms = clean_symptoms(symptoms)
        stats['symptoms_removed'] += (symptoms_before - len(symptoms))
        
        # Clean diseases
        indications = clean_diseases(indications)
        if len(indications) != indications_before:
            stats['diseases_normalized'] += 1
        
        # Structure side effects
        side_effects = parse_side_effects(side_effects_str)
        if side_effects:
            stats['side_effects_structured'] += 1
        
        # Update drug
        drug['symptoms'] = symptoms
        drug['indications'] = indications
        drug['side_effects'] = side_effects
        
        processed_drugs.append(drug)
    
    # Merge duplicate drugs
    print("\n🔄 Merging duplicate drugs...")
    drugs_before_merge = len(processed_drugs)
    processed_drugs = merge_duplicate_drugs(processed_drugs)
    stats['drugs_merged'] = drugs_before_merge - len(processed_drugs)
    stats['total_drugs_after'] = len(processed_drugs)
    
    # Save
    print(f"\n💾 Saving to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(processed_drugs, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(processed_drugs)} drugs")
    
    # Print statistics
    print("\n" + "="*80)
    print("📊 STATISTICS")
    print("="*80)
    print(f"\nDrugs:")
    print(f"   Before: {stats['total_drugs_before']}")
    print(f"   After:  {stats['total_drugs_after']}")
    print(f"   Merged: {stats['drugs_merged']}")
    
    print(f"\nSymptoms:")
    print(f"   Removed (side effects): {stats['symptoms_removed']}")
    print(f"   Reclassified to diseases: {stats['symptoms_reclassified']}")
    
    print(f"\nDiseases:")
    print(f"   Normalized: {stats['diseases_normalized']}")
    
    print(f"\nSide effects:")
    print(f"   Structured: {stats['side_effects_structured']}")
    
    # Collect unique entities
    all_symptoms = set()
    all_diseases = set()
    all_side_effects = set()
    
    for drug in processed_drugs:
        all_symptoms.update(drug['symptoms'])
        all_diseases.update(drug['indications'])
        all_side_effects.update(drug['side_effects'])
    
    print(f"\n📋 Unique entities:")
    print(f"   Symptoms:     {len(all_symptoms)}")
    print(f"   Diseases:     {len(all_diseases)}")
    print(f"   Side effects: {len(all_side_effects)}")
    
    # Create comprehensive mappings
    mappings = {
        'symptoms': sorted(all_symptoms),
        'diseases': sorted(all_diseases),
        'side_effects': sorted(all_side_effects),
        
        # User language mappings (for NER input normalization)
        'user_to_symptom': {
            **SYMPTOM_CANONICAL,
            # Add reverse mappings for common variations
            "tummy ache": "abdominal pain",
            "stomach ache": "abdominal pain",
            "belly pain": "abdominal pain",
            "sore throat": "throat pain",
            "runny nose": "nasal discharge",
            "stuffy nose": "nasal congestion",
            "throwing up": "vomiting",
            "feeling sick": "nausea",
            "dizzy": "dizziness",
            "tired": "fatigue",
            "sleepy": "drowsiness",
        },
        
        'user_to_disease': {
            **DISEASE_CANONICAL,
            # Add common user terms
            "sugar": "diabetes",
            "bp": "hypertension",
            "heart attack": "myocardial infarction",
            "stroke": "cerebrovascular accident",
        },
        
        # Classification (for validation)
        'entity_type': {}
    }
    
    # Add entity type classification
    for symptom in all_symptoms:
        mappings['entity_type'][symptom] = 'SYMPTOM'
    for disease in all_diseases:
        mappings['entity_type'][disease] = 'DISEASE'
    
    # Save mappings
    mappings_file = Path(output_file).parent / 'entity_mappings_final.json'
    print(f"\n💾 Saving entity mappings to: {mappings_file}")
    with open(mappings_file, 'w', encoding='utf-8') as f:
        json.dump(mappings, f, indent=2, ensure_ascii=False)
    
    # Print sample symptoms and diseases
    print("\n" + "="*80)
    print("📋 SAMPLE ENTITIES")
    print("="*80)
    
    print("\n✅ Symptoms (first 20):")
    for symptom in sorted(all_symptoms)[:20]:
        print(f"   • {symptom}")
    
    print("\n✅ Diseases (first 20):")
    for disease in sorted(all_diseases)[:20]:
        print(f"   • {disease}")
    
    print("\n" + "="*80)
    print("✅ NORMALIZATION COMPLETE!")
    print("="*80)
    
    return processed_drugs, mappings

if __name__ == "__main__":
    input_file = Path("data/raw/drug_data.json")
    output_file = Path("data/raw/drug_data_normalized.json")
    
    # Backup original
    backup_file = Path("data/raw/drug_data_before_normalization.json")
    print(f"\n📦 Creating backup: {backup_file}")
    import shutil
    shutil.copy(input_file, backup_file)
    
    # Process
    drugs, mappings = process_drug_data(input_file, output_file)
    
    print(f"\n📁 Files created:")
    print(f"   ✅ {output_file}")
    print(f"   ✅ {output_file.parent / 'entity_mappings_final.json'}")
    print(f"   ✅ {backup_file}")
    
    print("\n🎯 Next steps:")
    print("   1. Review drug_data_normalized.json")
    print("   2. Review entity_mappings_final.json")
    print("   3. If satisfied, replace drug_data.json:")
    print(f"      move {output_file} {input_file}")
    print("   4. Regenerate training data with new mappings")
    print("   5. Train the model")
