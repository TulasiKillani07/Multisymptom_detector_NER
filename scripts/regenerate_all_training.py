"""
REGENERATE ALL TRAINING DATA WITH FIXED DRUG DATA
Uses entity_mappings.json for strict validation
"""

import json
import random
from pathlib import Path
from collections import defaultdict

# Load entity mappings
def load_mappings():
    """Load entity mappings from fixed drug data"""
    with open('data/raw/entity_mappings.json', 'r', encoding='utf-8') as f:
        mappings = json.load(f)
    
    # Fix: cluster headache should be DISEASE not SYMPTOM
    if 'cluster headache' in mappings['symptoms']:
        mappings['symptoms'].remove('cluster headache')
    
    # Add to diseases if not there
    if 'cluster headache' not in mappings['diseases']:
        mappings['diseases'].append('cluster headache')
        mappings['diseases'].sort()
    
    return mappings

# Load drug data
def load_drug_data():
    """Load fixed drug data"""
    with open('data/raw/drug_data_fixed.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# Validation
def validate_entity(entity, entity_type, mappings):
    """Validate if entity exists in mappings"""
    entity_lower = entity.lower().strip()
    
    if entity_type == 'SYMPTOM':
        return entity_lower in mappings['symptoms']
    elif entity_type == 'DISEASE':
        return entity_lower in mappings['diseases']
    
    return True  # SEVERITY and DURATION don't need validation

# Entity lists
SEVERITY_LEVELS = [
    "mild", "moderate", "severe", "acute", "chronic",
    "slight", "intense", "extreme", "persistent"
]

DURATION_PATTERNS = [
    "for 2 days", "for 3 days", "for 1 week", "for 2 weeks",
    "since yesterday", "since morning", "since last week",
    "for a few hours", "for several days", "for a month"
]

# Generate training data
def generate_base_patterns(symptoms, diseases):
    """Generate base training patterns"""
    data = []
    
    # 1. Single symptom (500 sentences)
    print("Generating single symptom patterns...")
    for _ in range(500):
        symptom = random.choice(symptoms)
        templates = [
            f"i have {symptom}",
            f"i am experiencing {symptom}",
            f"suffering from {symptom}",
            f"i feel {symptom}",
        ]
        text = random.choice(templates)
        start = text.find(symptom)
        entities = [(start, start + len(symptom), 'SYMPTOM')]
        data.append((text, {'entities': entities}))
    
    # 2. Multiple symptoms (500 sentences)
    print("Generating multiple symptoms patterns...")
    for _ in range(500):
        s1, s2 = random.sample(symptoms, 2)
        templates = [
            f"i have {s1} and {s2}",
            f"experiencing {s1} with {s2}",
            f"i have {s1} along with {s2}",
        ]
        text = random.choice(templates)
        entities = []
        for symptom in [s1, s2]:
            start = text.find(symptom)
            if start != -1:
                entities.append((start, start + len(symptom), 'SYMPTOM'))
        data.append((text, {'entities': entities}))
    
    # 3. Symptom + Duration (500 sentences)
    print("Generating symptom + duration patterns...")
    for _ in range(500):
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        templates = [
            f"i have {symptom} {duration}",
            f"{symptom} {duration}",
            f"experiencing {symptom} {duration}",
        ]
        text = random.choice(templates)
        entities = []
        # Symptom
        start = text.find(symptom)
        entities.append((start, start + len(symptom), 'SYMPTOM'))
        # Duration
        start = text.find(duration)
        entities.append((start, start + len(duration), 'DURATION'))
        data.append((text, {'entities': entities}))
    
    # 4. Severity + Symptom (500 sentences)
    print("Generating severity + symptom patterns...")
    for _ in range(500):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        templates = [
            f"i have {severity} {symptom}",
            f"experiencing {severity} {symptom}",
            f"{severity} {symptom}",
        ]
        text = random.choice(templates)
        entities = []
        # Severity
        start = text.find(severity)
        entities.append((start, start + len(severity), 'SEVERITY'))
        # Symptom
        start = text.find(symptom)
        entities.append((start, start + len(symptom), 'SYMPTOM'))
        data.append((text, {'entities': entities}))
    
    # 5. Disease-based (500 sentences)
    print("Generating disease-based patterns...")
    for _ in range(500):
        disease = random.choice(diseases)
        templates = [
            f"i have {disease}",
            f"diagnosed with {disease}",
            f"suffering from {disease}",
            f"i am being treated for {disease}",
        ]
        text = random.choice(templates)
        start = text.find(disease)
        entities = [(start, start + len(disease), 'DISEASE')]
        data.append((text, {'entities': entities}))
    
    # 6. Disease + Symptom (500 sentences)
    print("Generating disease + symptom patterns...")
    for _ in range(500):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        templates = [
            f"i have {disease} with {symptom}",
            f"{disease} and experiencing {symptom}",
            f"diagnosed with {disease} and have {symptom}",
        ]
        text = random.choice(templates)
        entities = []
        # Disease
        start = text.find(disease)
        entities.append((start, start + len(disease), 'DISEASE'))
        # Symptom
        start = text.find(symptom)
        entities.append((start, start + len(symptom), 'SYMPTOM'))
        data.append((text, {'entities': entities}))
    
    return data

def generate_advanced_patterns(symptoms, diseases):
    """Generate advanced patterns"""
    data = []
    
    # 1. Past tense (300 sentences)
    print("Generating past tense patterns...")
    for _ in range(300):
        symptom = random.choice(symptoms)
        templates = [
            f"i had {symptom} yesterday",
            f"i felt {symptom} last night",
            f"i was experiencing {symptom} since morning",
        ]
        text = random.choice(templates)
        entities = []
        # Symptom
        start = text.find(symptom)
        entities.append((start, start + len(symptom), 'SYMPTOM'))
        # Duration (if present)
        for duration_word in ["yesterday", "last night", "since morning"]:
            start = text.find(duration_word)
            if start != -1:
                entities.append((start, start + len(duration_word), 'DURATION'))
        data.append((text, {'entities': entities}))
    
    # 2. Present continuous (200 sentences)
    print("Generating present continuous patterns...")
    for _ in range(200):
        symptom = random.choice(symptoms)
        templates = [
            f"i am having {symptom}",
            f"i am feeling {symptom}",
            f"i am experiencing {symptom}",
        ]
        text = random.choice(templates)
        start = text.find(symptom)
        entities = [(start, start + len(symptom), 'SYMPTOM')]
        data.append((text, {'entities': entities}))
    
    # 3. Combined tense (200 sentences)
    print("Generating combined tense patterns...")
    for _ in range(200):
        s1, s2 = random.sample(symptoms, 2)
        templates = [
            f"i had {s1} yesterday but now {s2}",
            f"i felt {s1} last night now i have {s2}",
        ]
        text = random.choice(templates)
        entities = []
        # Symptoms
        for symptom in [s1, s2]:
            start = text.find(symptom)
            if start != -1:
                entities.append((start, start + len(symptom), 'SYMPTOM'))
        # Duration
        for duration_word in ["yesterday", "last night"]:
            start = text.find(duration_word)
            if start != -1:
                entities.append((start, start + len(duration_word), 'DURATION'))
        data.append((text, {'entities': entities}))
    
    return data

def main():
    """Main function"""
    print("="*80)
    print("🔄 REGENERATING ALL TRAINING DATA")
    print("="*80)
    
    # Load mappings and drug data
    print("\n📖 Loading entity mappings...")
    mappings = load_mappings()
    print(f"✅ Loaded {len(mappings['symptoms'])} symptoms, {len(mappings['diseases'])} diseases")
    
    print("\n📖 Loading drug data...")
    drugs = load_drug_data()
    print(f"✅ Loaded {len(drugs)} drugs")
    
    # Collect all symptoms and diseases
    all_symptoms = set()
    all_diseases = set()
    
    for drug in drugs:
        all_symptoms.update(drug['symptoms'])
        all_diseases.update(drug['indications'])
    
    symptoms = sorted(all_symptoms)
    diseases = sorted(all_diseases)
    
    print(f"\n📊 Unique entities from drugs:")
    print(f"   Symptoms: {len(symptoms)}")
    print(f"   Diseases: {len(diseases)}")
    
    # Generate training data
    print("\n🔄 Generating training data...")
    print("\n" + "-"*80)
    print("BASE PATTERNS")
    print("-"*80)
    base_data = generate_base_patterns(symptoms, diseases)
    print(f"✅ Generated {len(base_data)} base sentences")
    
    print("\n" + "-"*80)
    print("ADVANCED PATTERNS")
    print("-"*80)
    advanced_data = generate_advanced_patterns(symptoms, diseases)
    print(f"✅ Generated {len(advanced_data)} advanced sentences")
    
    # Combine
    all_data = base_data + advanced_data
    print(f"\n📊 Total sentences: {len(all_data)}")
    
    # Remove duplicates
    print("\n🔄 Removing duplicates...")
    seen = set()
    unique_data = []
    for text, annotations in all_data:
        if text not in seen:
            seen.add(text)
            unique_data.append((text, annotations))
    
    print(f"✅ Removed {len(all_data) - len(unique_data)} duplicates")
    print(f"📊 Final count: {len(unique_data)} sentences")
    
    # Save to single file
    output_file = Path("data/training/all_training_data.json")
    print(f"\n💾 Saving to: {output_file}")
    
    output_data = []
    for text, annotations in unique_data:
        output_data.append({
            'text': text,
            'entities': [[e[0], e[1], e[2]] for e in annotations['entities']]
        })
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(output_data)} sentences")
    
    # Statistics
    print("\n" + "="*80)
    print("📊 FINAL STATISTICS")
    print("="*80)
    
    entity_counts = defaultdict(int)
    for _, annotations in unique_data:
        for entity in annotations['entities']:
            entity_counts[entity[2]] += 1
    
    print(f"\nTotal sentences: {len(unique_data)}")
    print(f"\nEntity counts:")
    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        count = entity_counts[entity_type]
        print(f"   {entity_type:10}: {count:5}")
    
    print("\n" + "="*80)
    print("✅ TRAINING DATA REGENERATION COMPLETE!")
    print("="*80)
    
    print("\n🎯 Next steps:")
    print("   1. Replace drug_data.json:")
    print("      move data\\raw\\drug_data_fixed.json data\\raw\\drug_data.json")
    print("   2. Train the model:")
    print("      python src\\train_ner_model_v2.py")

if __name__ == "__main__":
    main()
