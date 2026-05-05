"""
GENERATE NATURAL HUMAN LANGUAGE DATA
- Casual speech
- Broken grammar (real users)
- Paraphrases
- Complex multi-symptom realistic combinations
"""

import json
import random
from pathlib import Path
from collections import defaultdict

def load_mappings():
    with open('data/raw/entity_mappings_final.json', 'r', encoding='utf-8') as f:
        return json.load(f)

SEVERITY_CASUAL = [
    "really bad", "very bad", "terrible", "awful", "unbearable",
    "mild", "slight", "little bit", "somewhat", "pretty bad",
    "extreme", "intense", "severe", "chronic", "constant"
]

DURATION_CASUAL = [
    "since morning", "since yesterday", "since last night", "since 2 days",
    "for 3 days", "for a week", "for few days", "from yesterday",
    "since last week", "for long time", "for while now"
]

# Symptom paraphrases (natural variations)
SYMPTOM_PARAPHRASES = {
    "abdominal pain": ["stomach pain", "pain in stomach", "stomach ache", "tummy ache", "belly pain", "pain in belly"],
    "chest pain": ["pain in chest", "chest hurts", "chest tightness", "my chest is paining"],
    "headache": ["head pain", "my head hurts", "head is paining", "pain in head", "head ache"],
    "back pain": ["pain in back", "my back hurts", "back is paining", "pain in lower back"],
    "joint pain": ["pain in joints", "joints hurt", "joints are paining", "joint ache"],
    "muscle pain": ["muscle ache", "muscles hurt", "body ache", "body pain", "muscles are paining"],
    "nausea": ["feeling sick", "feel like vomiting", "want to vomit", "feeling nauseous"],
    "dizziness": ["feeling dizzy", "feel lightheaded", "head spinning", "feeling faint"],
    "fatigue": ["feeling tired", "very tired", "exhausted", "no energy", "feeling weak"],
    "shortness of breath": ["cant breathe properly", "breathing difficulty", "hard to breathe", "feeling breathless"],
    "fever": ["high temperature", "running fever", "body is hot", "feeling feverish"],
    "vomiting": ["throwing up", "puking", "vomited", "keep vomiting"],
    "constipation": ["cant pass stool", "difficulty in passing stool", "not able to go"],
    "diarrhea": ["loose motions", "frequent stools", "watery stools", "stomach upset"],
    "cough": ["coughing", "keep coughing", "cough problem"],
    "itching": ["skin itching", "feeling itchy", "itchy skin"],
}

def create_entity(text, entity_text, entity_type):
    """Create entity with validation"""
    start = text.find(entity_text)
    if start == -1:
        return None
    end = start + len(entity_text)
    if text[start:end] != entity_text:
        return None
    return [start, end, entity_type]

def get_paraphrase(symptom):
    """Get natural paraphrase of symptom"""
    if symptom in SYMPTOM_PARAPHRASES:
        return random.choice(SYMPTOM_PARAPHRASES[symptom])
    return symptom

def generate_natural_language_data(symptoms, diseases):
    """Generate natural, casual language data"""
    data = []
    
    print("\n" + "="*80)
    print("🗣️  GENERATING NATURAL HUMAN LANGUAGE DATA")
    print("="*80)
    
    # ========================================================================
    # 1. CASUAL SINGLE SYMPTOM (300)
    # ========================================================================
    print("\n1️⃣  Casual single symptom (300)...")
    casual_templates = [
        "my {s} is {sev}",
        "{s} is {sev}",
        "having {s}",
        "getting {s}",
        "{s} problem",
        "i keep getting {s}",
        "not feeling well",
        "feeling {s}",
    ]
    
    for _ in range(300):
        symptom = random.choice(symptoms)
        paraphrase = get_paraphrase(symptom)
        
        if random.random() < 0.5:
            # With severity
            sev = random.choice(["bad", "really bad", "terrible", "awful"])
            template = random.choice(["my {s} is {sev}", "{s} is {sev}", "{s} {sev}"])
            text = template.format(s=paraphrase, sev=sev)
            
            entities = [
                create_entity(text, sev, 'SEVERITY'),
                create_entity(text, paraphrase, 'SYMPTOM'),
            ]
        else:
            # Simple
            template = random.choice(["having {s}", "getting {s}", "{s} problem", "i keep getting {s}"])
            text = template.format(s=paraphrase)
            entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data)} sentences")
    
    # ========================================================================
    # 2. BROKEN GRAMMAR / CASUAL (400)
    # ========================================================================
    print("\n2️⃣  Broken grammar / casual speech (400)...")
    start_count = len(data)
    
    broken_templates = [
        # Missing words
        "{s} since {d}",
        "{s} from {d}",
        "having {s} {d}",
        
        # Casual phrasing
        "{s} is paining",
        "my {s} is hurting",
        "{s} hurting badly",
        "feels like {s}",
        
        # Incomplete
        "not feeling well since {d}",
        "feeling unwell {d}",
        "sick since {d}",
        
        # Mixed
        "{s} and also {s2}",
        "having {s} also {s2}",
    ]
    
    for _ in range(400):
        template = random.choice(broken_templates)
        
        if '{s2}' in template:
            s1 = random.choice(symptoms)
            s2 = random.choice(symptoms)
            p1 = get_paraphrase(s1)
            p2 = get_paraphrase(s2)
            text = template.format(s=p1, s2=p2)
            
            entities = [
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
            ]
        elif '{d}' in template:
            symptom = random.choice(symptoms)
            paraphrase = get_paraphrase(symptom)
            duration = random.choice(DURATION_CASUAL)
            text = template.format(s=paraphrase, d=duration)
            
            entities = [
                create_entity(text, paraphrase, 'SYMPTOM'),
                create_entity(text, duration, 'DURATION'),
            ]
        else:
            symptom = random.choice(symptoms)
            paraphrase = get_paraphrase(symptom)
            text = template.format(s=paraphrase)
            entities = [create_entity(text, paraphrase, 'SYMPTOM')]
        
        entities = [e for e in entities if e]
        if entities:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 3. PARAPHRASED COMBINATIONS (500)
    # ========================================================================
    print("\n3️⃣  Paraphrased combinations (500)...")
    start_count = len(data)
    
    paraphrase_templates = [
        "pain in {part} and {s2}",
        "{s1} with pain in {part}",
        "my {part} hurts and {s2}",
        "{s1} along with {part} pain",
        "having {s1} and {part} is paining",
    ]
    
    body_parts = {
        "stomach": "abdominal pain",
        "chest": "chest pain",
        "head": "headache",
        "back": "back pain",
        "joints": "joint pain",
        "muscles": "muscle pain",
    }
    
    for _ in range(500):
        template = random.choice(paraphrase_templates)
        part = random.choice(list(body_parts.keys()))
        part_symptom = body_parts[part]
        s2 = random.choice(symptoms)
        p2 = get_paraphrase(s2)
        
        if '{s1}' in template:
            s1 = random.choice(symptoms)
            p1 = get_paraphrase(s1)
            text = template.format(s1=p1, part=part, s2=p2)
            
            entities = [
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
            ]
        else:
            text = template.format(part=part, s2=p2)
            
            # Try to find "pain in {part}" or "{part} pain"
            entities = []
            pain_phrase = f"pain in {part}"
            if pain_phrase in text:
                e = create_entity(text, pain_phrase, 'SYMPTOM')
                if e: entities.append(e)
            else:
                pain_phrase = f"{part} pain"
                if pain_phrase in text:
                    e = create_entity(text, pain_phrase, 'SYMPTOM')
                    if e: entities.append(e)
            
            e = create_entity(text, p2, 'SYMPTOM')
            if e: entities.append(e)
        
        entities = [e for e in entities if e]
        if len(entities) >= 1:
            data.append({'text': text, 'entities': entities})
    
    print(f"   Generated {len(data) - start_count} sentences")
    
    # ========================================================================
    # 4. COMPLEX MULTI-SYMPTOM REALISTIC (600)
    # ========================================================================
    print("\n4️⃣  Complex multi-symptom realistic (600)...")
    start_count = len(data)
    
    complex_templates = [
        # With "also"
        "i have {s1} and also feeling {s2}",
        "{s1} and also {s2}",
        "having {s1} also {s2}",
        
        # With "with"
        "{s1} with {s2} since {d}",
        "having {s1} with {s2} from {d}",
        "{s1} along with {s2} {d}",
        
        # Natural flow
        "{s1} and {s2} since {d}",
        "i have {s1} {s2} and {s3}",
        "{s1} {s2} from {d}",
        
        # Severity included
        "{sev} {s1} with {s2}",
        "{sev} {s1} and also {s2}",
        "my {s1} is {sev} with {s2}",
        
        # Casual multi
        "having {s1} {s2} and {s3}",
        "{s1} plus {s2} since {d}",
        "getting {s1} and {s2}",
    ]
    
    for _ in range(600):
        template = random.choice(complex_templates)
        
        s1 = random.choice(symptoms)
        s2 = random.choice(symptoms)
        p1 = get_paraphrase(s1)
        p2 = get_paraphrase(s2)
        
        # Fill template
        if '{s3}' in template:
            s3 = random.choice(symptoms)
            p3 = get_paraphrase(s3)
            text = template.format(s1=p1, s2=p2, s3=p3)
            
            entities = [
                create_entity(text, p1, 'SYMPTOM'),
                create_entity(text, p2, 'SYMPTOM'),
                create_entity(text, p3, 'SYMPTOM'),
            ]
        elif '{sev}' in template:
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
    # 5. DISEASE WITH NATURAL SYMPTOMS (300)
    # ========================================================================
    print("\n5️⃣  Disease with natural symptoms (300)...")
    start_count = len(data)
    
    disease_templates = [
        "i have {d} and {s}",
        "my {d} is causing {s}",
        "{d} with {s}",
        "diagnosed with {d} having {s}",
        "{d} and also {s}",
    ]
    
    for _ in range(300):
        disease = random.choice(diseases)
        symptom = random.choice(symptoms)
        paraphrase = get_paraphrase(symptom)
        template = random.choice(disease_templates)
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
    print("🗣️  NATURAL HUMAN LANGUAGE DATA GENERATION")
    print("="*80)
    
    # Load mappings
    print("\n📖 Loading entity mappings...")
    mappings = load_mappings()
    symptoms = mappings['symptoms']
    diseases = mappings['diseases']
    
    print(f"✅ Loaded {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    # Generate data
    data = generate_natural_language_data(symptoms, diseases)
    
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
    
    # Save to separate file
    output_file = Path("data/training/natural_language_data.json")
    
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
    
    for item in unique_data:
        for entity in item['entities']:
            entity_counts[entity[2]] += 1
    
    print(f"\nTotal sentences: {len(unique_data)}")
    print(f"\nEntity counts:")
    for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
        count = entity_counts[entity_type]
        pct = count / sum(entity_counts.values()) * 100 if sum(entity_counts.values()) > 0 else 0
        print(f"   {entity_type:10}: {count:5} ({pct:5.1f}%)")
    
    # Sample examples
    print(f"\n📝 Sample examples:")
    for i, item in enumerate(random.sample(unique_data, min(10, len(unique_data))), 1):
        print(f"\n{i}. \"{item['text']}\"")
        print(f"   Entities: {len(item['entities'])}")
    
    print("\n" + "="*80)
    print("✅ NATURAL LANGUAGE DATA COMPLETE!")
    print("="*80)
    print("\n📁 Saved to: data/training/natural_language_data.json")
    print("📝 This is a SEPARATE file with natural, casual language")
    print("📝 Merge with final_training_data.json when ready")

if __name__ == "__main__":
    main()
