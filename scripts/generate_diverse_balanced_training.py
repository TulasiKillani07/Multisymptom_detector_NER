"""
GENERATE DIVERSE & BALANCED TRAINING DATA
- Limit repetition (max 5-10 examples per symptom)
- Add natural language variations
- Balance entity distribution
- Verify all offsets
"""

import json
import random
from pathlib import Path
from collections import defaultdict

# Load mappings
def load_mappings():
    with open('data/raw/entity_mappings_final.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# Entity lists
SEVERITY_LEVELS = [
    "mild", "moderate", "severe", "acute", "chronic",
    "slight", "intense", "extreme", "persistent", "occasional",
    "bad", "terrible", "unbearable"
]

DURATION_PATTERNS = [
    "for 2 days", "for 3 days", "for 1 week", "for 2 weeks", "for a month",
    "since yesterday", "since morning", "since last week", "since last night",
    "for a few hours", "for several days", "for a while", "from yesterday",
    "since 2 days", "from last night"
]

# Natural language templates (DIVERSE)
SYMPTOM_TEMPLATES = [
    # Direct statements (30%)
    "i have {symptom}",
    "i got {symptom}",
    "having {symptom}",
    
    # Feeling-based (20%)
    "i feel {symptom}",
    "feeling {symptom}",
    
    # Experience-based (20%)
    "experiencing {symptom}",
    "i am experiencing {symptom}",
    
    # Suffering (10%)
    "suffering from {symptom}",
    
    # Natural variations (20%)
    "{symptom} started suddenly",
    "constant {symptom}",
    "my {symptom} is bad",
    "getting {symptom}",
    "{symptom} problem",
]

MULTIPLE_SYMPTOM_TEMPLATES = [
    "{s1} and {s2}",
    "i have {s1} and {s2}",
    "{s1} with {s2}",
    "experiencing {s1} with {s2}",
    "{s1} along with {s2}",
    "i have {s1} along with {s2}",
    "both {s1} and {s2}",
    "{s1} plus {s2}",
]

SEVERITY_SYMPTOM_TEMPLATES = [
    "{severity} {symptom}",
    "i have {severity} {symptom}",
    "experiencing {severity} {symptom}",
    "{severity} {symptom} problem",
    "my {symptom} is {severity}",
    "really {severity} {symptom}",
]

DISEASE_TEMPLATES = [
    "i have {disease}",
    "diagnosed with {disease}",
    "suffering from {disease}",
    "i have been diagnosed with {disease}",
    "being treated for {disease}",
    "my {disease}",
]

DISEASE_SYMPTOM_TEMPLATES = [
    "i have {disease} with {symptom}",
    "{disease} and {symptom}",
    "diagnosed with {disease} and have {symptom}",
    "{disease} causing {symptom}",
    "my {disease} is causing {symptom}",
]

PAST_TENSE_TEMPLATES = [
    "i had {symptom} yesterday",
    "i felt {symptom} last night",
    "yesterday i had {symptom}",
    "{symptom} started yesterday",
    "i got {symptom} last week",
]

QUESTION_TEMPLATES = [
    "what medicine for {symptom}",
    "how to treat {symptom}",
    "medicine for {symptom}",
    "what to take for {symptom}",
    "treatment for {symptom}",
]

# Symptom variations (natural language)
SYMPTOM_VARIATIONS = {
    "shortness of breath": ["cant breathe properly", "breathing difficulty", "feeling breathless"],
    "abdominal pain": ["stomach pain", "tummy ache", "belly pain"],
    "headache": ["head pain", "my head hurts"],
    "nausea": ["feeling sick", "feel like vomiting"],
    "dizziness": ["feeling dizzy", "feel lightheaded"],
    "fatigue": ["feeling tired", "very tired", "exhausted"],
    "chest pain": ["pain in chest", "chest hurts"],
    "joint pain": ["pain in joints", "joints hurt"],
    "muscle pain": ["muscle ache", "muscles hurt", "body ache"],
}

def create_entity(text, entity_text, entity_type):
    """Create entity annotation with validation"""
    start = text.find(entity_text)
    if start == -1:
        return None
    end = start + len(entity_text)
    
    # Validate
    if text[start:end] != entity_text:
        return None
    
    return [start, end, entity_type]

def get_symptom_variation(symptom):
    """Get a variation of symptom if available"""
    if symptom in SYMPTOM_VARIATIONS and random.random() < 0.3:
        return random.choice(SYMPTOM_VARIATIONS[symptom])
    return symptom

def generate_balanced_training(symptoms, diseases, max_per_symptom=8, max_per_disease=5):
    """Generate balanced training data"""
    data = []
    symptom_count = defaultdict(int)
    disease_count = defaultdict(int)
    
    print("\n" + "="*80)
    print("🎯 GENERATING DIVERSE & BALANCED TRAINING DATA")
    print("="*80)
    
    # ========================================================================
    # 1. SINGLE SYMPTOM (Balanced - max 8 per symptom)
    # ========================================================================
    print("\n1️⃣  Single symptom patterns (balanced)...")
    for symptom in symptoms:
        count = 0
        while count < max_per_symptom and symptom_count[symptom] < max_per_symptom:
            # Use variation sometimes
            symptom_text = get_symptom_variation(symptom)
            template = random.choice(SYMPTOM_TEMPLATES)
            text = template.format(symptom=symptom_text)
            
            entities = [create_entity(text, symptom_text, 'SYMPTOM')]
            entities = [e for e in entities if e]
            
            if entities:
                data.append({'text': text, 'entities': entities})
                symptom_count[symptom] += 1
                count += 1
    
    print(f"   Generated {len(data)} sentences")
    
    # ========================================================================
    # 2. MULTIPLE SYMPTOMS (400)
    # ========================================================================
    print("\n2️⃣  Multiple symptoms patterns (400)...")
    start_count = len(data)
    for _ in range(400):
        s1, s2 = random.sample(symptoms, 2)
        template = random.choice(MULTIPLE_SYMPTOM_TEMPLATES)
        text = template.format(s1=s1, s2=s2)
        
        entities = [
            create_entity(text, s1, 'SYMPTOM'),
            create_entity(text, s2, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 3. SYMPTOM + DURATION (500)
    # ========================================================================
    print("\n3️⃣  Symptom + Duration patterns (500)...")
    start_count = len(data)
    for _ in range(500):
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        
        templates = [
            f"i have {{symptom}} {{duration}}",
            f"{{symptom}} {{duration}}",
            f"experiencing {{symptom}} {{duration}}",
            f"constant {{symptom}} {{duration}}",
            f"{{symptom}} started {{duration}}",
        ]
        
        template = random.choice(templates)
        text = template.format(symptom=symptom, duration=duration)
        
        entities = [
            create_entity(text, symptom, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 4. SEVERITY + SYMPTOM (500)
    # ========================================================================
    print("\n4️⃣  Severity + Symptom patterns (500)...")
    start_count = len(data)
    for _ in range(500):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        template = random.choice(SEVERITY_SYMPTOM_TEMPLATES)
        text = template.format(severity=severity, symptom=symptom)
        
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 5. SEVERITY + SYMPTOM + DURATION (400)
    # ========================================================================
    print("\n5️⃣  Severity + Symptom + Duration patterns (400)...")
    start_count = len(data)
    for _ in range(400):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        
        templates = [
            f"{{severity}} {{symptom}} {{duration}}",
            f"i have {{severity}} {{symptom}} {{duration}}",
            f"experiencing {{severity}} {{symptom}} {{duration}}",
            f"my {{symptom}} is {{severity}} {{duration}}",
        ]
        
        template = random.choice(templates)
        text = template.format(severity=severity, symptom=symptom, duration=duration)
        
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, symptom, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        
        if len(entities) == 3:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 6. DISEASE-BASED (Balanced - max 5 per disease)
    # ========================================================================
    print("\n6️⃣  Disease-based patterns (balanced)...")
    start_count = len(data)
    for disease in diseases:
        count = 0
        while count < max_per_disease and disease_count[disease] < max_per_disease:
            template = random.choice(DISEASE_TEMPLATES)
            text = template.format(disease=disease)
            
            entities = [create_entity(text, disease, 'DISEASE')]
            entities = [e for e in entities if e]
            
            if entities:
                data.append({'text': text, 'entities': entities})
                disease_count[disease] += 1
                count += 1
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 7. DISEASE + SYMPTOM (400)
    # ========================================================================
    print("\n7️⃣  Disease + Symptom patterns (400)...")
    start_count = len(data)
    for _ in range(400):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        template = random.choice(DISEASE_SYMPTOM_TEMPLATES)
        text = template.format(disease=disease, symptom=symptom)
        
        entities = [
            create_entity(text, disease, 'DISEASE'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 8. PAST TENSE (300)
    # ========================================================================
    print("\n8️⃣  Past tense patterns (300)...")
    start_count = len(data)
    for _ in range(300):
        symptom = random.choice(symptoms)
        template = random.choice(PAST_TENSE_TEMPLATES)
        text = template.format(symptom=symptom)
        
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        
        # Add duration if present
        for duration_word in ["yesterday", "last night", "last week"]:
            if duration_word in text:
                dur_entity = create_entity(text, duration_word, 'DURATION')
                if dur_entity:
                    entities.append(dur_entity)
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 9. QUESTION STYLE (300)
    # ========================================================================
    print("\n9️⃣  Question style patterns (300)...")
    start_count = len(data)
    for _ in range(300):
        symptom = random.choice(symptoms)
        template = random.choice(QUESTION_TEMPLATES)
        text = template.format(symptom=symptom)
        
        entities = [create_entity(text, symptom, 'SYMPTOM')]
        entities = [e for e in entities if e]
        
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 10. NATURAL COMBINATIONS (300)
    # ========================================================================
    print("\n🔟 Natural combination patterns (300)...")
    start_count = len(data)
    
    natural_templates = [
        "i have {s1} with {s2} since {duration}",
        "{s1} along with {s2} for {duration}",
        "{severity} {s1} and {s2}",
        "my {s1} is {severity} with {s2}",
        "{s1} started {duration} with {s2}",
    ]
    
    for _ in range(300):
        s1, s2 = random.sample(symptoms, 2)
        severity = random.choice(SEVERITY_LEVELS)
        duration = random.choice(["yesterday", "last night", "2 days", "1 week"])
        
        template = random.choice(natural_templates)
        text = template.format(s1=s1, s2=s2, severity=severity, duration=duration)
        
        entities = []
        for symptom in [s1, s2]:
            e = create_entity(text, symptom, 'SYMPTOM')
            if e:
                entities.append(e)
        
        if severity in text:
            e = create_entity(text, severity, 'SEVERITY')
            if e:
                entities.append(e)
        
        if duration in text:
            e = create_entity(text, duration, 'DURATION')
            if e:
                entities.append(e)
        
        if len(entities) >= 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    return data

def main():
    print("="*80)
    print("🎯 DIVERSE & BALANCED TRAINING DATA GENERATION")
    print("="*80)
    
    # Load mappings
    print("\n📖 Loading entity mappings...")
    mappings = load_mappings()
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"✅ Loaded {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    # Generate data
    data = generate_balanced_training(symptoms, diseases, max_per_symptom=5, max_per_disease=3)
    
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
    
    # Validate all offsets
    print("\n🔍 Validating all entity offsets...")
    invalid_count = 0
    for i, item in enumerate(unique_data):
        text = item['text']
        for entity in item['entities']:
            start, end, label = entity
            if text[start:end] == "":
                print(f"   ⚠️  Line {i}: Empty span [{start}:{end}]")
                invalid_count += 1
    
    if invalid_count == 0:
        print("✅ All offsets validated successfully!")
    else:
        print(f"⚠️  Found {invalid_count} invalid offsets")
    
    # Save
    output_file = Path("data/training/final_training_data.json")
    backup_file = Path("data/training/final_training_data_before_balance.json")
    
    # Backup old file
    if output_file.exists():
        import shutil
        shutil.copy(output_file, backup_file)
        print(f"\n📦 Backed up old file to: {backup_file}")
    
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
    
    # Check symptom distribution
    symptom_dist = defaultdict(int)
    for item in unique_data:
        for entity in item['entities']:
            if entity[2] == 'SYMPTOM':
                symptom_text = item['text'][entity[0]:entity[1]]
                symptom_dist[symptom_text] += 1
    
    print(f"\n📊 Symptom distribution (top 10):")
    for symptom, count in sorted(symptom_dist.items(), key=lambda x: -x[1])[:10]:
        print(f"   {symptom:30}: {count:3}")
    
    print("\n" + "="*80)
    print("✅ DIVERSE & BALANCED TRAINING DATA COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()
