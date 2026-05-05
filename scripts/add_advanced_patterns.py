"""
Add advanced patterns to training data:
1. Past tense
2. Present continuous
3. Future/intent queries
4. Combined tense
5. Cause/trigger based
6. Recovery/improvement
7. Advanced time expressions
8. Mixed order + tense
9. Multi-sentence input
10. Light paraphrases
"""

import json
import random
from pathlib import Path

def load_drug_data():
    """Load cleaned drug_data.json"""
    with open('data/raw/drug_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def extract_data(drugs):
    """Extract symptoms and diseases"""
    symptoms = set()
    diseases = set()
    
    for drug in drugs:
        symp = drug.get('symptoms', '')
        if symp:
            for s in symp.split(','):
                s = s.strip().lower()
                if s and len(s) > 2:
                    symptoms.add(s)
        
        ind = drug.get('indications', '')
        if ind:
            for d in ind.split(','):
                d = d.strip().lower()
                if d and len(d) > 2 and len(d) < 40:
                    diseases.add(d)
    
    return sorted(symptoms), sorted(diseases)

SEVERITY = ["mild", "moderate", "severe", "acute", "chronic"]

def create_entity(text, substring, label):
    """Create entity with proper offsets"""
    try:
        start = text.index(substring)
        return {"start": start, "end": start + len(substring), "label": label}
    except ValueError:
        return None

def generate_past_tense(symptoms, diseases):
    """1. Past tense patterns"""
    data = []
    
    templates = [
        "i had {s} yesterday",
        "i felt {s}",
        "i got {s} last night",
        "i was experiencing {s} since morning",
        "i had {sev} {s} yesterday",
        "i got {sev} {s} last night",
        "i had {s} for 2 days",
        "i experienced {s} last week",
        "i was having {s} since yesterday",
        "i suffered from {s} yesterday",
        "i had {d} last month",
        "i was diagnosed with {d} last year",
        "i got {d} recently",
        "i had {sev} {s} since morning",
        "i experienced {sev} {s} last night"
    ]
    
    for _ in range(400):
        s = random.choice(symptoms)
        d = random.choice(diseases)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{d}' in template:
            text = template.format(d=d)
            e = create_entity(text, d, "DISEASE")
            if e:
                data.append({"text": text, "entities": [e]})
        elif '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_present_continuous(symptoms, diseases):
    """2. Present continuous patterns"""
    data = []
    
    templates = [
        "i am having {s}",
        "i am feeling {s}",
        "i am experiencing {s}",
        "i am suffering from {s}",
        "i am having {sev} {s}",
        "i am feeling {sev} {s}",
        "i am experiencing {sev} {s}",
        "i am dealing with {s}",
        "i am having {s} right now",
        "i am experiencing {d}",
        "i am suffering from {d}",
        "i am dealing with {d}",
        "i am having {sev} {s} since morning",
        "i am feeling {sev} {s} for 2 days"
    ]
    
    for _ in range(300):
        s = random.choice(symptoms)
        d = random.choice(diseases)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{d}' in template:
            text = template.format(d=d)
            e = create_entity(text, d, "DISEASE")
            if e:
                data.append({"text": text, "entities": [e]})
        elif '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_future_intent(symptoms, diseases):
    """3. Future/intent queries"""
    data = []
    
    templates = [
        "if i get {s} what should i do",
        "what to take if {s} starts",
        "medicine for {s} if it continues",
        "what if i have {s}",
        "if {s} happens what medicine",
        "what to do for {sev} {s}",
        "medicine if i get {s}",
        "what if {d} occurs",
        "if i develop {s} what to take",
        "what medicine if {s} worsens"
    ]
    
    for _ in range(200):
        s = random.choice(symptoms)
        d = random.choice(diseases)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{d}' in template:
            text = template.format(d=d)
            e = create_entity(text, d, "DISEASE")
            if e:
                data.append({"text": text, "entities": [e]})
        elif '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_combined_tense(symptoms):
    """4. Combined tense (realistic speech)"""
    data = []
    
    templates = [
        "i had {s1} yesterday but now i have {s2}",
        "i was experiencing {s1} but now feeling {s2}",
        "i had {sev1} {s1} yesterday but now {sev2} {s2}",
        "i was having {s1} but now i have {s2}",
        "i felt {s1} yesterday now i feel {s2}",
        "i had {s1} last night but now {s2}",
        "i was suffering from {s1} but now {s2}",
        "i experienced {s1} yesterday but now {s2}"
    ]
    
    for _ in range(250):
        s1, s2 = random.sample(symptoms, 2)
        sev1, sev2 = random.sample(SEVERITY, 2)
        template = random.choice(templates)
        
        if '{sev1}' in template:
            text = template.format(sev1=sev1, s1=s1, sev2=sev2, s2=s2)
            entities = []
            e1 = create_entity(text, sev1, "SEVERITY")
            e2 = create_entity(text, s1, "SYMPTOM")
            e3 = create_entity(text, sev2, "SEVERITY")
            e4 = create_entity(text, s2, "SYMPTOM")
            if all([e1, e2, e3, e4]):
                entities = [e1, e2, e3, e4]
                data.append({"text": text, "entities": entities})
        else:
            text = template.format(s1=s1, s2=s2)
            e1 = create_entity(text, s1, "SYMPTOM")
            e2 = create_entity(text, s2, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
    
    return data

def generate_cause_trigger(symptoms):
    """5. Cause/trigger based sentences"""
    data = []
    
    templates = [
        "after eating i got {s}",
        "after running i had {s}",
        "cold weather causing {s}",
        "after exercise i felt {s}",
        "stress triggered {s}",
        "after meal i experienced {s}",
        "walking caused {s}",
        "after work i got {sev} {s}",
        "cold air triggered {sev} {s}",
        "after eating i had {sev} {s}"
    ]
    
    for _ in range(200):
        s = random.choice(symptoms)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_recovery_improvement(symptoms):
    """6. Recovery/improvement language"""
    data = []
    
    templates = [
        "{s1} reduced but still {s2}",
        "{s1} is less now",
        "{s1} stopped but {s2} remains",
        "{s1} improved but {s2} continues",
        "{sev1} {s1} reduced but still {sev2} {s2}",
        "{s1} is better but {s2} persists",
        "{s1} decreased but {s2} started",
        "no more {s1} but {s2} continues"
    ]
    
    for _ in range(200):
        s1, s2 = random.sample(symptoms, 2)
        sev1, sev2 = random.sample(SEVERITY, 2)
        template = random.choice(templates)
        
        if '{sev1}' in template:
            text = template.format(sev1=sev1, s1=s1, sev2=sev2, s2=s2)
            entities = []
            e1 = create_entity(text, sev1, "SEVERITY")
            e2 = create_entity(text, s1, "SYMPTOM")
            e3 = create_entity(text, sev2, "SEVERITY")
            e4 = create_entity(text, s2, "SYMPTOM")
            if all([e1, e2, e3, e4]):
                entities = [e1, e2, e3, e4]
                data.append({"text": text, "entities": entities})
        elif '{s2}' in template:
            text = template.format(s1=s1, s2=s2)
            e1 = create_entity(text, s1, "SYMPTOM")
            e2 = create_entity(text, s2, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s1=s1)
            e = create_entity(text, s1, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_advanced_time(symptoms):
    """7. Advanced time expressions"""
    data = []
    
    time_expressions = [
        "last night", "since last week", "from yesterday evening",
        "since this morning", "from last night", "since last month",
        "for the past week", "since few days", "from yesterday afternoon"
    ]
    
    templates = [
        "i have {s} {time}",
        "{s} {time}",
        "experiencing {s} {time}",
        "{sev} {s} {time}",
        "i have {sev} {s} {time}"
    ]
    
    for _ in range(250):
        s = random.choice(symptoms)
        sev = random.choice(SEVERITY)
        time = random.choice(time_expressions)
        template = random.choice(templates)
        
        if '{sev}' in template:
            text = template.format(sev=sev, s=s, time=time)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            e3 = create_entity(text, time, "DURATION")
            if e1 and e2 and e3:
                data.append({"text": text, "entities": [e1, e2, e3]})
        else:
            text = template.format(s=s, time=time)
            e1 = create_entity(text, s, "SYMPTOM")
            e2 = create_entity(text, time, "DURATION")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
    
    return data

def generate_mixed_order_tense(symptoms):
    """8. Mixed order + tense"""
    data = []
    
    templates = [
        "yesterday i had {s}",
        "since morning i was experiencing {s}",
        "last night {sev} {s}",
        "from yesterday i have {s}",
        "since last week {sev} {s}",
        "yesterday {s} started",
        "last night i got {sev} {s}",
        "since morning {s} continues"
    ]
    
    for _ in range(200):
        s = random.choice(symptoms)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def generate_multi_sentence(symptoms):
    """9. Multi-sentence input"""
    data = []
    
    templates = [
        "i had {s1} yesterday. today i have {s2}",
        "i was experiencing {s1}. now feeling {s2}",
        "{s1} started yesterday. now {s2} also",
        "i had {sev1} {s1} yesterday. today {sev2} {s2}",
        "i felt {s1}. now i have {s2}",
        "{s1} was there. now {s2} started"
    ]
    
    for _ in range(200):
        s1, s2 = random.sample(symptoms, 2)
        sev1, sev2 = random.sample(SEVERITY, 2)
        template = random.choice(templates)
        
        if '{sev1}' in template:
            text = template.format(sev1=sev1, s1=s1, sev2=sev2, s2=s2)
            entities = []
            e1 = create_entity(text, sev1, "SEVERITY")
            e2 = create_entity(text, s1, "SYMPTOM")
            e3 = create_entity(text, sev2, "SEVERITY")
            e4 = create_entity(text, s2, "SYMPTOM")
            if all([e1, e2, e3, e4]):
                entities = [e1, e2, e3, e4]
                data.append({"text": text, "entities": entities})
        else:
            text = template.format(s1=s1, s2=s2)
            e1 = create_entity(text, s1, "SYMPTOM")
            e2 = create_entity(text, s2, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
    
    return data

def generate_light_paraphrases(symptoms, diseases):
    """10. Light paraphrases"""
    data = []
    
    templates = [
        "suffering from {s}",
        "dealing with {s}",
        "having issues with {s}",
        "troubled by {s}",
        "bothered by {s}",
        "suffering from {sev} {s}",
        "dealing with {sev} {s}",
        "having {sev} {s}",
        "troubled by {sev} {s}",
        "suffering from {d}",
        "dealing with {d}",
        "living with {d}"
    ]
    
    for _ in range(250):
        s = random.choice(symptoms)
        d = random.choice(diseases)
        sev = random.choice(SEVERITY)
        template = random.choice(templates)
        
        if '{d}' in template:
            text = template.format(d=d)
            e = create_entity(text, d, "DISEASE")
            if e:
                data.append({"text": text, "entities": [e]})
        elif '{sev}' in template:
            text = template.format(sev=sev, s=s)
            e1 = create_entity(text, sev, "SEVERITY")
            e2 = create_entity(text, s, "SYMPTOM")
            if e1 and e2:
                data.append({"text": text, "entities": [e1, e2]})
        else:
            text = template.format(s=s)
            e = create_entity(text, s, "SYMPTOM")
            if e:
                data.append({"text": text, "entities": [e]})
    
    return data

def main():
    print("="*80)
    print("ADDING ADVANCED PATTERNS TO TRAINING DATA")
    print("="*80)
    
    print("\n1. Loading drug data...")
    drugs = load_drug_data()
    symptoms, diseases = extract_data(drugs)
    print(f"   ✅ {len(symptoms)} symptoms, {len(diseases)} diseases")
    
    print("\n2. Generating advanced patterns...")
    
    patterns = {
        'past_tense': generate_past_tense(symptoms, diseases),
        'present_continuous': generate_present_continuous(symptoms, diseases),
        'future_intent': generate_future_intent(symptoms, diseases),
        'combined_tense': generate_combined_tense(symptoms),
        'cause_trigger': generate_cause_trigger(symptoms),
        'recovery_improvement': generate_recovery_improvement(symptoms),
        'advanced_time': generate_advanced_time(symptoms),
        'mixed_order_tense': generate_mixed_order_tense(symptoms),
        'multi_sentence': generate_multi_sentence(symptoms),
        'light_paraphrases': generate_light_paraphrases(symptoms, diseases)
    }
    
    for name, data in patterns.items():
        print(f"   ✅ {name}: {len(data)} sentences")
    
    print("\n3. Saving new pattern files...")
    output_dir = Path('data/training')
    
    for name, data in patterns.items():
        output_file = output_dir / f"{name}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"   ✅ {name}.json saved")
    
    total = sum(len(data) for data in patterns.values())
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"New patterns added: {total} sentences")
    print(f"New categories: {len(patterns)}")
    print("\n✅ Advanced patterns generated successfully!")
    print("="*80)

if __name__ == "__main__":
    main()
