"""
GENERATE FINAL CLEAN NATURAL LANGUAGE DATA
- Only natural, grammatically correct phrases
- Proper verb forms
- Questions included
- Temporal expressions
- Clean labeling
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

# CLEAN paraphrases (only natural ones)
CLEAN_PARAPHRASES = {
    "abdominal pain": ["stomach pain", "pain in stomach", "tummy ache"],
    "chest pain": ["pain in chest"],
    "headache": ["head pain"],
    "back pain": ["pain in back"],
    "joint pain": ["pain in joints"],
    "muscle pain": ["body ache"],
    "nausea": ["feeling sick"],
    "dizziness": ["feeling dizzy"],
    "fatigue": ["feeling tired"],
    "shortness of breath": ["trouble breathing", "breathing difficulty"],
    "fever": ["high temperature"],
    "vomiting": ["throwing up"],
    "diarrhea": ["loose motions"],
}

SEVERITY = ["mild", "moderate", "severe", "really bad", "very bad", "terrible", "awful"]
DURATION = ["since yesterday", "since morning", "since last night", "for 3 days", "for a week", "from yesterday", "since last week"]

def generate_final_clean_data(symptoms, diseases):
    data = []
    
    print("\n" + "="*80)
    print("🎯 GENERATING FINAL CLEAN NATURAL DATA")
    print("="*80)
    
    # ========================================================================
    # 1. SIMPLE CASUAL (200)
    # ========================================================================
    print("\n1️⃣  Simple casual (200)...")
    
    templates = [
        "i have {s}",
        "having {s}",
        "getting {s}",
        "my {s} is {sev}",
        "{s} is {sev}",
    ]
    
    for _ in range(200):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(CLEAN_PARAPHRASES.get(symptom, [symptom]))
        
        if random.random() < 0.4:
            sev = random.choice(SEVERITY)
            template = random.choice(["my {s} is {sev}", "{s} is {sev}"])
            text = template.format(s=paraphrase, sev=sev)
            entities = [
                create_entity(text, sev, 'SEVERITY'),
                create_entity(text, paraphrase, 'SYMPTOM'),
            ]
        else:
            template = random.choice(["i have {s}", "having {s}", "getting {s}"])
            text = template.format(s=paraphrase)
            entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data)} sentences")
    
    # ========================================================================
    # 2. MULTIPLE SYMPTOMS (300)
    # ========================================================================
    print("\n2️⃣  Multiple symptoms (300)...")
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
        p1 = random.choice(CLEAN_PARAPHRASES.get(s1, [s1]))
        p2 = random.choice(CLEAN_PARAPHRASES.get(s2, [s2]))
        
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
    # 3. WITH DURATION (400)
    # ========================================================================
    print("\n3️⃣  With duration (400)...")
    start_count = len(data)
    
    templates = [
        "{s} {d}",
        "i have {s} {d}",
        "{s} started {d}",
        "having {s} {d}",
        "{s} problem {d}",
    ]
    
    for _ in range(400):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(CLEAN_PARAPHRASES.get(symptom, [symptom]))
        duration = random.choice(DURATION)
        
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
    # 4. SEVERITY + SYMPTOM + DURATION (300)
    # ========================================================================
    print("\n4️⃣  Severity + Symptom + Duration (300)...")
    start_count = len(data)
    
    templates = [
        "{sev} {s} {d}",
        "i have {sev} {s} {d}",
        "my {s} is {sev} {d}",
    ]
    
    for _ in range(300):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(CLEAN_PARAPHRASES.get(symptom, [symptom]))
        severity = random.choice(SEVERITY)
        duration = random.choice(DURATION)
        
        template = random.choice(templates)
        text = template.format(sev=severity, s=paraphrase, d=duration)
        
        entities = [
            create_entity(text, severity, 'SEVERITY'),
            create_entity(text, paraphrase, 'SYMPTOM'),
            create_entity(text, duration, 'DURATION'),
        ]
        entities = [e for e in entities if e]
        if len(entities) == 3:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 5. COMPLEX REALISTIC (300)
    # ========================================================================
    print("\n5️⃣  Complex realistic (300)...")
    start_count = len(data)
    
    templates = [
        "i have {s1} and also {s2}",
        "{s1} with {s2} {d}",
        "having {s1} and {s2} {d}",
        "{sev} {s1} with {s2}",
        "{sev} {s1} and {s2}",
        "{s1} along with {s2} {d}",
    ]
    
    for _ in range(300):
        s1, s2 = random.sample(symptoms, 2)
        p1 = random.choice(CLEAN_PARAPHRASES.get(s1, [s1]))
        p2 = random.choice(CLEAN_PARAPHRASES.get(s2, [s2]))
        
        template = random.choice(templates)
        
        if '{sev}' in template:
            sev = random.choice(SEVERITY)
            text = template.format(s1=p1, s2=p2, sev=sev)
            entities = [
                create_entity(text, sev, 'SEVERITY'),
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
            ]
        elif '{d}' in template:
            duration = random.choice(DURATION)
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
    # 6. QUESTIONS (300)
    # ========================================================================
    print("\n6️⃣  Questions (300)...")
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
        "is {s} dangerous",
        "when to see doctor for {s}",
    ]
    
    for _ in range(300):
        symptom = random.choice(symptoms)
        paraphrase = random.choice(CLEAN_PARAPHRASES.get(symptom, [symptom]))
        template = random.choice(question_templates)
        text = template.format(s=paraphrase)
        
        entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 7. DISEASE WITH SYMPTOMS (200)
    # ========================================================================
    print("\n7️⃣  Disease with symptoms (200)...")
    start_count = len(data)
    
    templates = [
        "i have {d} and {s}",
        "my {d} is causing {s}",
        "{d} with {s}",
        "diagnosed with {d} and have {s}",
        "{d} and also {s}",
    ]
    
    for _ in range(200):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        paraphrase = random.choice(CLEAN_PARAPHRASES.get(symptom, [symptom]))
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
    print("🎯 FINAL CLEAN NATURAL LANGUAGE DATA")
    print("="*80)
    
    mappings = load_mappings()
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"\n✅ Loaded {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    data = generate_final_clean_data(symptoms, diseases)
    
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
    
    # Validate - remove any with broken phrases
    print("\n🔍 Validating...")
    broken_phrases = [
        "cant pass stool", "cant breathe", "getting coughing", 
        "having coughing", "getting sweating", "very tired"
    ]
    
    validated = []
    removed = 0
    for item in unique_data:
        text = item['text']
        has_broken = any(phrase in text for phrase in broken_phrases)
        if not has_broken:
            validated.append(item)
        else:
            removed += 1
    
    print(f"✅ Removed {removed} sentences with broken phrases")
    print(f"📊 Final validated: {len(validated)} sentences")
    
    # Save
    output_file = Path("data/training/natural_language_data.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(validated, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Saved to: {output_file}")
    
    # Stats
    from collections import defaultdict
    entity_counts = defaultdict(int)
    for item in validated:
        for entity in item['entities']:
            entity_counts[entity[2]] += 1
    
    print("\n" + "="*80)
    print("📊 FINAL STATISTICS")
    print("="*80)
    print(f"\nTotal: {len(validated)}")
    print(f"\nEntities:")
    for et in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        c = entity_counts[et]
        p = c / sum(entity_counts.values()) * 100 if sum(entity_counts.values()) > 0 else 0
        print(f"   {et:10}: {c:5} ({p:5.1f}%)")
    
    # Sample
    print(f"\n✅ Sample examples:")
    import random
    for i, item in enumerate(random.sample(validated, min(15, len(validated))), 1):
        print(f"{i:2}. {item['text']}")
    
    print("\n" + "="*80)
    print("✅ FINAL CLEAN DATA COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()
