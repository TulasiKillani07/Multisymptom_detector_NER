"""
GENERATE TRAINING DATA WITH MINIMAL REPETITION
- Only 2-3 examples per symptom for single patterns
- Focus on complex combinations
- Natural language variety
"""

import json
import random
from pathlib import Path
from collections import defaultdict

# Load mappings
def load_mappings():
    with open('data/raw/entity_mappings_final.json', 'r', encoding='utf-8') as f:
        return json.load(f)

SEVERITY_LEVELS = [
    "mild", "moderate", "severe", "acute", "chronic",
    "slight", "intense", "extreme", "persistent", "bad", "terrible"
]

DURATION_PATTERNS = [
    "for 2 days", "for 3 days", "for 1 week", "for 2 weeks",
    "since yesterday", "since morning", "since last week", "since last night",
    "for a few hours", "for several days", "from yesterday", "since 2 days"
]

def create_entity(text, entity_text, entity_type):
    """Create entity with validation"""
    start = text.find(entity_text)
    if start == -1:
        return None
    end = start + len(entity_text)
    if text[start:end] != entity_text:
        return None
    return [start, end, entity_type]

def generate_minimal_repetition_training(symptoms, diseases):
    """Generate training with minimal repetition"""
    data = []
    symptom_single_count = defaultdict(int)
    
    print("\n" + "="*80)
    print("🎯 GENERATING MINIMAL REPETITION TRAINING DATA")
    print("="*80)
    
    # ========================================================================
    # 1. SINGLE SYMPTOM - ONLY 2 PER SYMPTOM (102 total)
    # ========================================================================
    print("\n1️⃣  Single symptom (2 per symptom only)...")
    for symptom in symptoms:
        if symptom_single_count[symptom] < 2:
            # First example - simple
            templates = ["i have {s}", "{s}", "experiencing {s}"]
            text = random.choice(templates).format(s=symptom)
            entities = [create_entity(text, symptom, 'SYMPTOM')]
            entities = [e for e in entities if e]
            if entities:
                data.append({'text': text, 'entities': entities})
                symptom_single_count[symptom] += 1
            
            # Second example - with context
            if symptom_single_count[symptom] < 2:
                templates = ["{s} started today", "constant {s}", "{s} problem"]
                text = random.choice(templates).format(s=symptom)
                entities = [create_entity(text, symptom, 'SYMPTOM')]
                entities = [e for e in entities if e]
                if entities:
                    data.append({'text': text, 'entities': entities})
                    symptom_single_count[symptom] += 1
    
    print(f"   Generated {len(data)} sentences")
    
    # ========================================================================
    # 2. MULTIPLE SYMPTOMS (500)
    # ========================================================================
    print("\n2️⃣  Multiple symptoms (500)...")
    start_count = len(data)
    templates = [
        "{s1} and {s2}",
        "{s1} with {s2}",
        "i have {s1} and {s2}",
        "{s1} along with {s2}",
        "both {s1} and {s2}",
        "{s1} plus {s2}",
        "experiencing {s1} with {s2}",
    ]
    
    for _ in range(500):
        s1, s2 = random.sample(symptoms, 2)
        template = random.choice(templates)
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
    # 3. SYMPTOM + DURATION (600)
    # ========================================================================
    print("\n3️⃣  Symptom + Duration (600)...")
    start_count = len(data)
    templates = [
        "{s} {d}",
        "i have {s} {d}",
        "{s} started {d}",
        "constant {s} {d}",
        "experiencing {s} {d}",
        "{s} problem {d}",
    ]
    
    for _ in range(600):
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        template = random.choice(templates)
        text = template.format(s=symptom, d=duration)
        
        entities = [
            create_entity(text, symptom, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 4. SEVERITY + SYMPTOM (600)
    # ========================================================================
    print("\n4️⃣  Severity + Symptom (600)...")
    start_count = len(data)
    templates = [
        "{sev} {s}",
        "i have {sev} {s}",
        "{sev} {s} problem",
        "my {s} is {sev}",
        "experiencing {sev} {s}",
        "really {sev} {s}",
    ]
    
    for _ in range(600):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        template = random.choice(templates)
        text = template.format(sev=severity, s=symptom)
        
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 5. SEVERITY + SYMPTOM + DURATION (500)
    # ========================================================================
    print("\n5️⃣  Severity + Symptom + Duration (500)...")
    start_count = len(data)
    templates = [
        "{sev} {s} {d}",
        "i have {sev} {s} {d}",
        "{sev} {s} started {d}",
        "my {s} is {sev} {d}",
    ]
    
    for _ in range(500):
        severity = random.choice(SEVERITY_LEVELS)
        symptom = random.choice(symptoms)
        duration = random.choice(DURATION_PATTERNS)
        template = random.choice(templates)
        text = template.format(sev=severity, s=symptom, d=duration)
        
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
    # 6. DISEASE - ONLY 2 PER DISEASE (858 total)
    # ========================================================================
    print("\n6️⃣  Disease-based (2 per disease only)...")
    start_count = len(data)
    disease_count = defaultdict(int)
    
    for disease in diseases:
        if disease_count[disease] < 2:
            templates = ["i have {d}", "diagnosed with {d}", "{d}"]
            text = random.choice(templates).format(d=disease)
            entities = [create_entity(text, disease, 'DISEASE')]
            entities = [e for e in entities if e]
            if entities:
                data.append({'text': text, 'entities': entities})
                disease_count[disease] += 1
            
            if disease_count[disease] < 2:
                templates = ["my {d}", "being treated for {d}"]
                text = random.choice(templates).format(d=disease)
                entities = [create_entity(text, disease, 'DISEASE')]
                entities = [e for e in entities if e]
                if entities:
                    data.append({'text': text, 'entities': entities})
                    disease_count[disease] += 1
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 7. DISEASE + SYMPTOM (400)
    # ========================================================================
    print("\n7️⃣  Disease + Symptom (400)...")
    start_count = len(data)
    templates = [
        "i have {d} with {s}",
        "{d} and {s}",
        "{d} causing {s}",
        "my {d} is causing {s}",
        "diagnosed with {d} and have {s}",
    ]
    
    for _ in range(400):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        template = random.choice(templates)
        text = template.format(d=disease, s=symptom)
        
        entities = [
            create_entity(text, disease, 'DISEASE'),
            create_entity(text, symptom, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 8. COMPLEX COMBINATIONS (500)
    # ========================================================================
    print("\n8️⃣  Complex combinations (500)...")
    start_count = len(data)
    
    templates = [
        # 3 symptoms
        "{s1} and {s2} with {s3}",
        "i have {s1} {s2} and {s3}",
        
        # Symptom + symptom + duration
        "{s1} and {s2} {d}",
        "i have {s1} with {s2} {d}",
        "{s1} along with {s2} {d}",
        
        # Severity + multiple symptoms
        "{sev} {s1} and {s2}",
        "{sev} {s1} with {s2}",
        
        # Disease + symptom + duration
        "i have {dis} with {s} {d}",
        "{dis} causing {s} {d}",
        
        # Past tense
        "i had {s} yesterday",
        "yesterday i had {s}",
        "{s} started yesterday",
        
        # Questions
        "what medicine for {s}",
        "how to treat {s}",
        "treatment for {s}",
    ]
    
    for _ in range(500):
        template = random.choice(templates)
        
        # Fill template based on placeholders
        if '{s1}' in template:
            s1, s2 = random.sample(symptoms, 2)
            s3 = random.choice(symptoms) if '{s3}' in template else None
            sev = random.choice(SEVERITY_LEVELS) if '{sev}' in template else None
            d = random.choice(DURATION_PATTERNS) if '{d}' in template else None
            
            text = template.format(
                s1=s1, s2=s2, s3=s3 if s3 else '',
                sev=sev if sev else '', d=d if d else ''
            ).strip()
            
            entities = []
            for s in [s1, s2, s3]:
                if s:
                    e = create_entity(text, s, 'SYMPTOM')
                    if e: entities.append(e)
            if sev:
                e = create_entity(text, sev, 'SEVERITY')
                if e: entities.append(e)
            if d:
                e = create_entity(text, d, 'DURATION')
                if e: entities.append(e)
        
        elif '{dis}' in template:
            dis = random.choice(diseases)
            s = random.choice(symptoms)
            d = random.choice(DURATION_PATTERNS) if '{d}' in template else None
            
            text = template.format(dis=dis, s=s, d=d if d else '').strip()
            
            entities = [
                create_entity(text, dis, 'DISEASE'),
                create_entity(text, s, 'SYMPTOM'),
            ]
            if d:
                e = create_entity(text, d, 'DURATION')
                if e: entities.append(e)
        
        else:
            s = random.choice(symptoms)
            text = template.format(s=s)
            entities = [create_entity(text, s, 'SYMPTOM')]
            
            # Add duration for past tense
            if 'yesterday' in text:
                e = create_entity(text, 'yesterday', 'DURATION')
                if e: entities.append(e)
        
        entities = [e for e in entities if e]
        if len(entities) >= 1:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    return data

def main():
    print("="*80)
    print("🎯 MINIMAL REPETITION TRAINING DATA")
    print("="*80)
    
    # Load mappings
    print("\n📖 Loading entity mappings...")
    mappings = load_mappings()
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"✅ Loaded {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    # Generate data
    data = generate_minimal_repetition_training(symptoms, diseases)
    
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
    
    # Validate offsets
    print("\n🔍 Validating offsets...")
    invalid = 0
    for item in unique_data:
        text = item['text']
        for entity in item['entities']:
            if text[entity[0]:entity[1]] == "":
                invalid += 1
    
    if invalid == 0:
        print("✅ All offsets valid!")
    else:
        print(f"⚠️  {invalid} invalid offsets")
    
    # Backup and save
    output_file = Path("data/training/final_training_data.json")
    backup_file = Path("data/training/final_training_data_before_minimal.json")
    
    if output_file.exists():
        import shutil
        shutil.copy(output_file, backup_file)
        print(f"\n📦 Backed up to: {backup_file}")
    
    print(f"\n💾 Saving to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unique_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(unique_data)} sentences")
    
    # Statistics
    print("\n" + "="*80)
    print("📊 STATISTICS")
    print("="*80)
    
    from collections import defaultdict
    entity_counts = defaultdict(int)
    symptom_counts = defaultdict(int)
    
    for item in unique_data:
        for entity in item['entities']:
            entity_counts[entity[2]] += 1
            if entity[2] == 'SYMPTOM':
                symptom_text = item['text'][entity[0]:entity[1]]
                symptom_counts[symptom_text] += 1
    
    print(f"\nTotal sentences: {len(unique_data)}")
    print(f"\nEntity counts:")
    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        count = entity_counts[entity_type]
        pct = count / sum(entity_counts.values()) * 100
        print(f"   {entity_type:10}: {count:5} ({pct:5.1f}%)")
    
    print(f"\n📊 Symptom distribution (top 10):")
    for symptom, count in sorted(symptom_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"   {symptom:30}: {count:3}")
    
    print(f"\n📊 Symptom distribution (bottom 10):")
    for symptom, count in sorted(symptom_counts.items(), key=lambda x: x[1])[:10]:
        print(f"   {symptom:30}: {count:3}")
    
    print("\n" + "="*80)
    print("✅ MINIMAL REPETITION TRAINING COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()
