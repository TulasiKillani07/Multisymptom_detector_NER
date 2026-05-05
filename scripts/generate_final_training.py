"""
GENERATE FINAL TRAINING DATA
Uses normalized drug data and entity mappings
Generates comprehensive, validated training data
"""

import json
import random
from pathlib import Path
from collections import defaultdict

# Load mappings
def load_mappings():
    """Load final entity mappings"""
    with open('data/raw/entity_mappings_final.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# Load drug data
def load_drug_data():
    """Load normalized drug data"""
    with open('data/raw/drug_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# Entity lists
SEVERITY_LEVELS = [
    "mild", "moderate", "severe", "acute", "chronic",
    "slight", "intense", "extreme", "persistent", "occasional"
]

DURATION_PATTERNS = [
    "for 2 days", "for 3 days", "for 1 week", "for 2 weeks", "for a month",
    "since yesterday", "since morning", "since last week", "since last night",
    "for a few hours", "for several days", "for a while"
]

def create_entity(text, entity_text, entity_type):
    """Create entity annotation"""
    start = text.find(entity_text)
    if start == -1:
        return None
    return [start, start + len(entity_text), entity_type]

def generate_training_data(symptoms, diseases):
    """Generate comprehensive training data"""
    data = []
    
    print("\n" + "="*80)
    print("🔄 GENERATING TRAINING DATA")
    print("="*80)
    
    # ========================================================================
    # BASE PATTERNS (3000 sentences)
    # ========================================================================
    
    # 1. Single symptom (600)
    print("\n1️⃣  Single symptom patterns (600)...")
    for _ in range(600):
        symptom = random.choice(symptoms)
        templates = [
            f"i have {symptom}",
            f"i am experiencing {symptom}",
            f"suffering from {symptom}",
            f"i feel {symptom}",
            f"i am having {symptom}",
        ]
        text = random.choice(templates)
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    # 2. Multiple symptoms (500)
    print("2️⃣  Multiple symptoms patterns (500)...")
    for _ in range(500):
        s1, s2 = random.sample(symptoms, 2)
        templates = [
            f"i have {s1} and {s2}",
            f"experiencing {s1} with {s2}",
            f"i have {s1} along with {s2}",
            f"{s1} and {s2}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, s1, 'SYMPTOM'),
            create_entity(text, s2, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    # 3. Symptom + Duration (500)
    print("3️⃣  Symptom + Duration patterns (500)...")
    for _ in range(500):
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        templates = [
            f"i have {symptom} {duration}",
            f"{symptom} {duration}",
            f"experiencing {symptom} {duration}",
            f"i have been having {symptom} {duration}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, symptom, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    # 4. Severity + Symptom (500)
    print("4️⃣  Severity + Symptom patterns (500)...")
    for _ in range(500):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        templates = [
            f"i have {severity} {symptom}",
            f"experiencing {severity} {symptom}",
            f"{severity} {symptom}",
            f"suffering from {severity} {symptom}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    # 5. Severity + Symptom + Duration (400)
    print("5️⃣  Severity + Symptom + Duration patterns (400)...")
    for _ in range(400):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        templates = [
            f"i have {severity} {symptom} {duration}",
            f"{severity} {symptom} {duration}",
            f"experiencing {severity} {symptom} {duration}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, symptom, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 3:
            data.append({'text': text, 'entities': entities})
    
    # 6. Disease-based (500)
    print("6️⃣  Disease-based patterns (500)...")
    for _ in range(500):
        disease = random.choice(diseases)
        templates = [
            f"i have {disease}",
            f"diagnosed with {disease}",
            f"suffering from {disease}",
            f"i am being treated for {disease}",
            f"i have been diagnosed with {disease}",
        ]
        text = random.choice(templates)
        entities = [create_entity(text, disease, 'DISEASE')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    # ========================================================================
    # ADVANCED PATTERNS (2000 sentences)
    # ========================================================================
    
    # 7. Disease + Symptom (400)
    print("7️⃣  Disease + Symptom patterns (400)...")
    for _ in range(400):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        templates = [
            f"i have {disease} with {symptom}",
            f"{disease} and experiencing {symptom}",
            f"diagnosed with {disease} and have {symptom}",
            f"i have {disease} and {symptom}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, disease, 'DISEASE'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    # 8. Past tense (400)
    print("8️⃣  Past tense patterns (400)...")
    for _ in range(400):
        symptom = random.choice(symptoms)
        templates = [
            f"i had {symptom} yesterday",
            f"i felt {symptom} last night",
            f"i was experiencing {symptom} since morning",
            f"i had {symptom} last week",
            f"yesterday i had {symptom}",
        ]
        text = random.choice(templates)
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        
        # Add duration if present
        for duration_word in ["yesterday", "last night", "since morning", "last week"]:
            if duration_word in text:
                dur_entity = create_entity(text, duration_word, 'DURATION')
                if dur_entity:
                    entities.append(dur_entity)
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    # 9. Present continuous (300)
    print("9️⃣  Present continuous patterns (300)...")
    for _ in range(300):
        symptom = random.choice(symptoms)
        templates = [
            f"i am having {symptom}",
            f"i am feeling {symptom}",
            f"i am experiencing {symptom}",
            f"currently experiencing {symptom}",
        ]
        text = random.choice(templates)
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    # 10. Combined tense (300)
    print("🔟 Combined tense patterns (300)...")
    for _ in range(300):
        s1, s2 = random.sample(symptoms, 2)
        templates = [
            f"i had {s1} yesterday but now {s2}",
            f"i felt {s1} last night now i have {s2}",
            f"yesterday {s1} but today {s2}",
        ]
        text = random.choice(templates)
        entities = [
            create_entity(text, s1, 'SYMPTOM'),
            create_entity(text, s2, 'SYMPTOM'),
        ]
        
        # Add duration
        for duration_word in ["yesterday", "last night", "today"]:
            if duration_word in text:
                dur_entity = create_entity(text, duration_word, 'DURATION')
                if dur_entity:
                    entities.append(dur_entity)
        
        entities = [e for e in entities if e]
        if len(entities) >= 2:
            data.append({'text': text, 'entities': entities})
    
    # 11. Question style (300)
    print("1️⃣1️⃣  Question style patterns (300)...")
    for _ in range(300):
        symptom = random.choice(symptoms)
        templates = [
            f"what medicine for {symptom}",
            f"how to treat {symptom}",
            f"medicine for {symptom}",
            f"what to take for {symptom}",
        ]
        text = random.choice(templates)
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    # 12. Colloquial/User language (300)
    print("1️⃣2️⃣  Colloquial patterns (300)...")
    colloquial_symptoms = {
        "tummy ache": "abdominal pain",
        "stomach ache": "abdominal pain",
        "throwing up": "vomiting",
        "feeling sick": "nausea",
        "runny nose": "nasal discharge",
        "stuffy nose": "nasal congestion",
    }
    
    for _ in range(300):
        if random.random() < 0.5 and colloquial_symptoms:
            # Use colloquial term
            colloquial, formal = random.choice(list(colloquial_symptoms.items()))
            templates = [
                f"i have {colloquial}",
                f"experiencing {colloquial}",
                f"{colloquial} since morning",
            ]
            text = random.choice(templates)
            # Label with colloquial term (as user would say it)
            entities = [create_entity(text, colloquial, 'SYMPTOM')]
        else:
            # Regular symptom
            symptom = random.choice(symptoms)
            templates = [
                f"i got {symptom}",
                f"having {symptom}",
                f"feeling {symptom}",
            ]
            text = random.choice(templates)
            entities = [create_entity(text, symptom, 'SYMPTOM')]
        
        # Add duration if present
        if "since morning" in text:
            dur_entity = create_entity(text, "since morning", 'DURATION')
            if dur_entity:
                entities.append(dur_entity)
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    return data

def main():
    """Main function"""
    print("="*80)
    print("🎯 FINAL TRAINING DATA GENERATION")
    print("="*80)
    
    # Load mappings
    print("\n📖 Loading entity mappings...")
    mappings = load_mappings()
    print(f"✅ Loaded {len(mappings['symptoms'])} symptoms, {len(mappings['diseases'])} diseases")
    
    # Load drug data
    print("\n📖 Loading drug data...")
    drugs = load_drug_data()
    print(f"✅ Loaded {len(drugs)} drugs")
    
    # Collect entities
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"\n📊 Entity counts:")
    print(f"   Symptoms: {len(symptoms)}")
    print(f"   Diseases: {len(diseases)}")
    
    # Generate data
    data = generate_training_data(symptoms, diseases)
    
    print(f"\n📊 Generated {len(data)} sentences")
    
    # Remove duplicates
    print("\n🔄 Removing duplicates...")
    seen = set()
    unique_data = []
    for item in data:
        text = item['text']
        if text not in seen:
            seen.add(text)
            unique_data.append(item)
    
    print(f"✅ Removed {len(data) - len(unique_data)} duplicates")
    print(f"📊 Final count: {len(unique_data)} sentences")
    
    # Save
    output_file = Path("data/training/final_training_data.json")
    print(f"\n💾 Saving to: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unique_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(unique_data)} sentences")
    
    # Statistics
    print("\n" + "="*80)
    print("📊 FINAL STATISTICS")
    print("="*80)
    
    entity_counts = defaultdict(int)
    for item in unique_data:
        for entity in item['entities']:
            entity_counts[entity[2]] += 1
    
    print(f"\nTotal sentences: {len(unique_data)}")
    print(f"\nEntity counts:")
    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        count = entity_counts[entity_type]
        print(f"   {entity_type:10}: {count:5}")
    
    print("\n" + "="*80)
    print("✅ TRAINING DATA GENERATION COMPLETE!")
    print("="*80)
    
    print("\n🎯 Next step:")
    print("   Train the model:")
    print("      python src\\train_ner_model_v2.py")

if __name__ == "__main__":
    main()
