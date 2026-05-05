"""
GENERATE HIGH-QUALITY NATURAL LANGUAGE DATA
- No invalid patterns
- Proper grammar (but casual)
- Paraphrases
- Questions
- Realistic combinations
"""

import json
import random
from pathlib import Path

def load_mappings():
    with open('data/raw/entity_mappings_final.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def create_entity(text, entity_text, entity_type):
    start = text.find(entity_text)
    if start == -1:
        return None
    end = start + len(entity_text)
    if text[start:end] != entity_text:
        return None
    return [start, end, entity_type]

# Symptom paraphrases
PARAPHRASES = {
    "abdominal pain": ["stomach pain", "pain in stomach", "tummy ache", "belly pain"],
    "chest pain": ["pain in chest", "chest hurts"],
    "headache": ["head pain", "my head hurts"],
    "back pain": ["pain in back", "my back hurts"],
    "joint pain": ["pain in joints", "joints hurt"],
    "muscle pain": ["body ache", "muscles hurt"],
    "nausea": ["feeling sick", "feel like vomiting"],
    "dizziness": ["feeling dizzy", "feel lightheaded"],
    "fatigue": ["feeling tired", "very tired", "exhausted"],
    "shortness of breath": ["cant breathe properly", "breathing difficulty"],
    "fever": ["high temperature", "running fever"],
    "vomiting": ["throwing up", "puking"],
    "constipation": ["cant pass stool", "difficulty in passing stool"],
    "diarrhea": ["loose motions", "watery stools"],
    "cough": ["coughing"],
}

SEVERITY_CASUAL = ["really bad", "very bad", "terrible", "awful", "unbearable", "severe", "mild", "slight"]
DURATION_CASUAL = ["since morning", "since yesterday", "since last night", "for 3 days", "for a week", "from yesterday"]

def generate_quality_natural_data(symptoms, diseases):
    data = []
    
    print("\n" + "="*80)
    print("🎯 GENERATING HIGH-QUALITY NATURAL DATA")
    print("="*80)
    
    # ========================================================================
    # 1. CASUAL SINGLE SYMPTOM (200)
    # ========================================================================
    print("\n1️⃣  Casual single symptom (200)...")
    
    templates = [
        "my {s} is {sev}",
        "{s} is {sev}",
        "having {s}",
        "getting {s}",
        "i keep getting {s}",
    ]
    
    for _ in range(200):
        symptom = random.choice(symptoms)
        paraphrase = PARAPHRASES.get(symptom, [symptom])[0] if symptom in PARAPHRASES else symptom
        
        if random.random() < 0.4:
            # With severity
            sev = random.choice(SEVERITY_CASUAL)
            template = random.choice(["my {s} is {sev}", "{s} is {sev}"])
            text = template.format(s=paraphrase, sev=sev)
            entities = [
                create_entity(text, sev, 'SEVERITY'),
                create_entity(text, paraphrase, 'SYMPTOM'),
            ]
        else:
            # Simple
            template = random.choice(["having {s}", "getting {s}", "i keep getting {s}"])
            text = template.format(s=paraphrase)
            entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data)} sentences")
    
    # ========================================================================
    # 2. PARAPHRASED COMBINATIONS (300)
    # ========================================================================
    print("\n2️⃣  Paraphrased combinations (300)...")
    start_count = len(data)
    
    templates = [
        "{s1} and {s2}",
        "{s1} with {s2}",
        "i have {s1} and {s2}",
        "{s1} along with {s2}",
        "having {s1} and {s2}",
    ]
    
    for _ in range(300):
        s1, s2 = random.sample(symptoms, 2)
        p1 = random.choice(PARAPHRASES.get(s1, [s1]))
        p2 = random.choice(PARAPHRASES.get(s2, [s2]))
        
        template = random.choice(templates)
        text = template.format(s1=p1, s2=p2)
        
        entities = [
            create_entity(text, p1, 'SYMPTOM'),
            create_entity(text, p2, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 3. WITH DURATION (300)
    # ========================================================================
    print("\n3️⃣  With duration (300)...")
    start_count = len(data)
    
    templates = [
        "{s} {d}",
        "i have {s} {d}",
        "{s} started {d}",
        "having {s} {d}",
    ]
    
    for _ in range(300):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(PARAPHRASES.get(symptom, [symptom]))
        duration = random.choice(DURATION_CASUAL)
        
        template = random.choice(templates)
        text = template.format(s=paraphrase, d=duration)
        
        entities = [
            create_entity(text, paraphrase, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 4. COMPLEX REALISTIC (400)
    # ========================================================================
    print("\n4️⃣  Complex realistic (400)...")
    start_count = len(data)
    
    templates = [
        "i have {s1} and also feeling {s2}",
        "{s1} with {s2} {d}",
        "having {s1} and {s2} {d}",
        "{s1} along with {s2} {d}",
        "{sev} {s1} with {s2}",
        "{sev} {s1} and {s2}",
    ]
    
    for _ in range(400):
        s1, s2 = random.sample(symptoms, 2)
        p1 = random.choice(PARAPHRASES.get(s1, [s1]))
        p2 = random.choice(PARAPHRASES.get(s2, [s2]))
        
        template = random.choice(templates)
        
        if '{sev}' in template:
            sev = random.choice(SEVERITY_CASUAL)
            text = template.format(s1=p1, s2=p2, sev=sev)
            entities = [
                create_entity(text, sev, 'SEVERITY'),
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
            ]
        elif '{d}' in template:
            duration = random.choice(DURATION_CASUAL)
            text = template.format(s1=p1, s2=p2, d=duration)
            entities = [
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
                create_entity(text, duration, 'DURATION'),
            ]
        else:
            text = template.format(s1=p1, s2=p2)
            entities = [
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
            ]
        
        entities = [e for e in entities if e]
        if len(entities) >= 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 5. QUESTIONS (200)
    # ========================================================================
    print("\n5️⃣  Questions (200)...")
    start_count = len(data)
    
    question_templates = [
        "why am i getting {s}",
        "what causes {s}",
        "is {s} normal",
        "why do i have {s}",
        "what is causing {s}",
        "is {s} serious",
        "should i worry about {s}",
        "how to treat {s}",
        "what medicine for {s}",
    ]
    
    for _ in range(200):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(PARAPHRASES.get(symptom, [symptom]))
        template = random.choice(question_templates)
        text = template.format(s=paraphrase)
        
        entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 6. DISEASE WITH SYMPTOMS (200)
    # ========================================================================
    print("\n6️⃣  Disease with symptoms (200)...")
    start_count = len(data)
    
    templates = [
        "i have {d} and {s}",
        "my {d} is causing {s}",
        "{d} with {s}",
        "diagnosed with {d} having {s}",
    ]
    
    for _ in range(200):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        paraphrase = random.choice(PARAPHRASES.get(symptom, [symptom]))
        template = random.choice(templates)
        text = template.format(d=disease, s=paraphrase)
        
        entities = [
            create_entity(text, disease, 'DISEASE'),
            create_entity(text, paraphrase, 'SYMPTOM'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 2:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    return data

def main():
    print("="*80)
    print("🎯 HIGH-QUALITY NATURAL LANGUAGE DATA")
    print("="*80)
    
    mappings = load_mappings()
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"\n✅ Loaded {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    data = generate_quality_natural_data(symptoms, diseases)
    
    print(f"\n📊 Generated {len(data)} sentences")
    
    # Remove duplicates
    seen = set()
    unique_data = []
    for item in data:
        if item['text'] not in seen:
            seen.add(item['text'])
            unique_data.append(item)
    
    print(f"✅ Removed {len(data) - len(unique_data)} duplicates")
    print(f"📊 Final: {len(unique_data)} sentences")
    
    # Save
    output_file = Path("data/training/natural_language_data.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(unique_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Saved to: {output_file}")
    
    # Stats
    from collections import defaultdict
    entity_counts = defaultdict(int)
    for item in unique_data:
        for entity in item['entities']:
            entity_counts[entity[2]] += 1
    
    print("\n" + "="*80)
    print("📊 STATISTICS")
    print("="*80)
    print(f"\nTotal: {len(unique_data)}")
    print(f"\nEntities:")
    for et in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        c = entity_counts[et]
        p = c / sum(entity_counts.values()) * 100 if sum(entity_counts.values()) > 0 else 0
        print(f"   {et:10}: {c:5} ({p:5.1f}%)")
    
    print("\n✅ COMPLETE!")

if __name__ == "__main__":
    main()
