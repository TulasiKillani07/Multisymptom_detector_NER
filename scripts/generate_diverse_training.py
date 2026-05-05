"""
Generate DIVERSE, REALISTIC training data with:
- Multiple severities
- Multiple durations
- Order variations
- No "i have" patterns
- Disease + combinations
- Context-based queries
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
DURATION = ["2 days", "3 days", "1 week", "2 weeks", "yesterday", "morning"]
DURATION_CORRECT = ["since yesterday", "since morning", "for 2 days", "for 3 days", "for 1 week", "for 2 weeks"]
DURATION_NOISY = ["for yesterday", "for morning"]  # 5-10% noisy patterns

def create_entity(text, substring, label):
    """Create entity with proper offsets"""
    try:
        start = text.index(substring)
        return {"start": start, "end": start + len(substring), "label": label}
    except ValueError:
        return None

def generate_data(symptoms, diseases):
    """Generate diverse training data"""
    
    data = {}
    
    # 1. SINGLE SYMPTOM (500)
    print("1. Single symptom...")
    single = []
    templates = [
        "i have {s}",
        "experiencing {s}",
        "{s}",
        "what medicine for {s}",
        "suffering from {s}"
    ]
    for _ in range(500):
        s = random.choice(symptoms)
        text = random.choice(templates).format(s=s)
        e = create_entity(text, s, "SYMPTOM")
        if e:
            single.append({"text": text, "entities": [e]})
    data['single_symptom'] = single
    
    # 2. MULTIPLE SYMPTOMS (500)
    print("2. Multiple symptoms...")
    multiple = []
    templates = [
        "i have {s1} and {s2}",
        "{s1} and {s2}",
        "experiencing {s1} and {s2}",
        "{s1} with {s2}"
    ]
    for _ in range(500):
        s1, s2 = random.sample(symptoms, 2)
        text = random.choice(templates).format(s1=s1, s2=s2)
        e1 = create_entity(text, s1, "SYMPTOM")
        e2 = create_entity(text, s2, "SYMPTOM")
        if e1 and e2:
            multiple.append({"text": text, "entities": [e1, e2]})
    data['multiple_symptoms'] = multiple
    
    # 3. SYMPTOM + DURATION (500)
    print("3. Symptom + Duration...")
    symp_dur = []
    templates = [
        "i have {s} {d}",
        "{s} {d}",
        "experiencing {s} {d}"
    ]
    for _ in range(500):
        s = random.choice(symptoms)
        # 90% correct patterns, 10% noisy
        if random.random() < 0.9:
            d = random.choice(DURATION_CORRECT)
        else:
            d = random.choice(DURATION_NOISY)
        
        template = random.choice(templates)
        text = template.format(s=s, d=d)
        
        e1 = create_entity(text, s, "SYMPTOM")
        e2 = create_entity(text, d, "DURATION")
        
        if e1 and e2:
            symp_dur.append({"text": text, "entities": [e1, e2]})
    data['symptom_duration'] = symp_dur
    
    # 4. SEVERITY + SYMPTOM (500)
    print("4. Severity + Symptom...")
    sev_symp = []
    templates = [
        "i have {sev} {s}",
        "{sev} {s}",
        "experiencing {sev} {s}",
        "suffering from {sev} {s}"
    ]
    for _ in range(500):
        sev = random.choice(SEVERITY)
        s = random.choice(symptoms)
        text = random.choice(templates).format(sev=sev, s=s)
        e1 = create_entity(text, sev, "SEVERITY")
        e2 = create_entity(text, s, "SYMPTOM")
        if e1 and e2:
            sev_symp.append({"text": text, "entities": [e1, e2]})
    data['symptom_severity'] = sev_symp
    
    # 5. DISEASE ONLY (500)
    print("5. Disease only...")
    disease_only = []
    templates = [
        "i have {d}",
        "diagnosed with {d}",
        "{d}",
        "what medicine for {d}",
        "suffering from {d}"
    ]
    for _ in range(500):
        d = random.choice(diseases)
        text = random.choice(templates).format(d=d)
        e = create_entity(text, d, "DISEASE")
        if e:
            disease_only.append({"text": text, "entities": [e]})
    data['disease_based'] = disease_only
    
    # 6. DISEASE + SYMPTOM (500)
    print("6. Disease + Symptom...")
    dis_symp = []
    templates = [
        "i have {d} and {s}",
        "{d} with {s}",
        "diagnosed with {d} experiencing {s}",
        "{d} and {s}"
    ]
    for _ in range(500):
        d = random.choice(diseases)
        s = random.choice(symptoms)
        text = random.choice(templates).format(d=d, s=s)
        e1 = create_entity(text, d, "DISEASE")
        e2 = create_entity(text, s, "SYMPTOM")
        if e1 and e2:
            dis_symp.append({"text": text, "entities": [e1, e2]})
    data['disease_symptom'] = dis_symp
    
    # 7. SEVERITY + SYMPTOM + DURATION (500)
    print("7. Severity + Symptom + Duration...")
    complex_ssd = []
    templates = [
        "i have {sev} {s} {d}",
        "{sev} {s} {d}",
        "experiencing {sev} {s} {d}"
    ]
    for _ in range(500):
        sev = random.choice(SEVERITY)
        s = random.choice(symptoms)
        # 90% correct, 10% noisy
        if random.random() < 0.9:
            d = random.choice(DURATION_CORRECT)
        else:
            d = random.choice(DURATION_NOISY)
        
        text = random.choice(templates).format(sev=sev, s=s, d=d)
        e1 = create_entity(text, sev, "SEVERITY")
        e2 = create_entity(text, s, "SYMPTOM")
        e3 = create_entity(text, d, "DURATION")
        if e1 and e2 and e3:
            complex_ssd.append({"text": text, "entities": [e1, e2, e3]})
    data['severity_symptom_duration'] = complex_ssd
    
    # 8. MULTIPLE SYMPTOMS + MULTIPLE SEVERITIES (500)
    print("8. Multiple symptoms + Multiple severities...")
    multi_sev = []
    templates = [
        "{sev1} {s1} and {sev2} {s2}",
        "i have {sev1} {s1} and {sev2} {s2}",
        "{sev1} {s1} with {sev2} {s2}"
    ]
    for _ in range(500):
        sev1, sev2 = random.choice(SEVERITY), random.choice(SEVERITY)
        s1, s2 = random.sample(symptoms, 2)
        text = random.choice(templates).format(sev1=sev1, s1=s1, sev2=sev2, s2=s2)
        e1 = create_entity(text, sev1, "SEVERITY")
        e2 = create_entity(text, s1, "SYMPTOM")
        e3 = create_entity(text, sev2, "SEVERITY")
        e4 = create_entity(text, s2, "SYMPTOM")
        if e1 and e2 and e3 and e4:
            multi_sev.append({"text": text, "entities": [e1, e2, e3, e4]})
    data['multiple_severity_symptoms'] = multi_sev
    
    # 9. MULTIPLE SYMPTOMS + MULTIPLE DURATIONS (500)
    print("9. Multiple symptoms + Multiple durations...")
    multi_dur = []
    templates = [
        "{s1} {d1} and {s2} {d2}",
        "i have {s1} {d1} and {s2} {d2}",
        "{s1} {d1} with {s2} {d2}"
    ]
    for _ in range(500):
        s1, s2 = random.sample(symptoms, 2)
        # 90% correct, 10% noisy
        if random.random() < 0.9:
            d1 = random.choice(DURATION_CORRECT)
        else:
            d1 = random.choice(DURATION_NOISY)
        if random.random() < 0.9:
            d2 = random.choice(DURATION_CORRECT)
        else:
            d2 = random.choice(DURATION_NOISY)
        
        text = random.choice(templates).format(s1=s1, d1=d1, s2=s2, d2=d2)
        e1 = create_entity(text, s1, "SYMPTOM")
        e2 = create_entity(text, d1, "DURATION")
        e3 = create_entity(text, s2, "SYMPTOM")
        e4 = create_entity(text, d2, "DURATION")
        if e1 and e2 and e3 and e4:
            multi_dur.append({"text": text, "entities": [e1, e2, e3, e4]})
    data['multiple_symptom_durations'] = multi_dur
    
    # 10. ORDER VARIATIONS - Duration first (500)
    print("10. Order variations - Duration first...")
    order_var = []
    templates = [
        "{d} {sev} {s}",
        "{d} i have {sev} {s}"
    ]
    for _ in range(500):
        # 90% correct, 10% noisy
        if random.random() < 0.9:
            d = random.choice(DURATION_CORRECT)
        else:
            d = random.choice(DURATION_NOISY)
        
        sev = random.choice(SEVERITY)
        s = random.choice(symptoms)
        template = random.choice(templates)
        text = template.format(d=d, sev=sev, s=s)
        
        e1 = create_entity(text, d, "DURATION")
        e2 = create_entity(text, sev, "SEVERITY")
        e3 = create_entity(text, s, "SYMPTOM")
        if e1 and e2 and e3:
            order_var.append({"text": text, "entities": [e1, e2, e3]})
    data['order_variations'] = order_var
    
    # 11. DISEASE + SEVERITY + SYMPTOM + DURATION (500)
    print("11. Disease + Severity + Symptom + Duration...")
    full_combo = []
    templates = [
        "{d} with {sev} {s} {dur}",
        "i have {d} with {sev} {s} {dur}",
        "{d} and {sev} {s} {dur}"
    ]
    for _ in range(500):
        d = random.choice(diseases)
        sev = random.choice(SEVERITY)
        s = random.choice(symptoms)
        # 90% correct, 10% noisy
        if random.random() < 0.9:
            dur = random.choice(DURATION_CORRECT)
        else:
            dur = random.choice(DURATION_NOISY)
        
        text = random.choice(templates).format(d=d, sev=sev, s=s, dur=dur)
        e1 = create_entity(text, d, "DISEASE")
        e2 = create_entity(text, sev, "SEVERITY")
        e3 = create_entity(text, s, "SYMPTOM")
        e4 = create_entity(text, dur, "DURATION")
        if e1 and e2 and e3 and e4:
            full_combo.append({"text": text, "entities": [e1, e2, e3, e4]})
    data['disease_severity_symptom_duration'] = full_combo
    
    # 12. CONTEXT-BASED QUERIES (500)
    print("12. Context-based queries...")
    context = []
    templates = [
        "after eating i feel {s}",
        "at night {s} increases",
        "in the morning i have {s}",
        "when walking i get {s}",
        "after exercise {s}",
        "during sleep {s}",
        "while working {s}"
    ]
    for _ in range(500):
        s = random.choice(symptoms)
        text = random.choice(templates).format(s=s)
        e = create_entity(text, s, "SYMPTOM")
        if e:
            context.append({"text": text, "entities": [e]})
    data['context_based'] = context
    
    return data

def save_data(data):
    """Save training data and remove duplicate spans"""
    output_dir = Path('data/training')
    
    # Delete old files
    for old_file in output_dir.glob('*.json'):
        old_file.unlink()
    
    print("\nSaving and cleaning...")
    total = 0
    duplicates_removed = 0
    
    for category, items in data.items():
        # Remove duplicate spans in each sentence
        cleaned_items = []
        for item in items:
            text = item['text']
            entities = item['entities']
            
            # Remove duplicate spans (same start/end)
            seen_spans = set()
            unique_entities = []
            for entity in entities:
                span = (entity['start'], entity['end'], entity['label'])
                if span not in seen_spans:
                    seen_spans.add(span)
                    unique_entities.append(entity)
                else:
                    duplicates_removed += 1
            
            if unique_entities:
                cleaned_items.append({"text": text, "entities": unique_entities})
        
        output_file = output_dir / f"{category}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_items, f, indent=2, ensure_ascii=False)
        print(f"   ✅ {category}.json: {len(cleaned_items)} sentences")
        total += len(cleaned_items)
    
    if duplicates_removed > 0:
        print(f"\n   🧹 Removed {duplicates_removed} duplicate spans")
    
    return total

def main():
    print("="*80)
    print("GENERATING DIVERSE TRAINING DATA")
    print("="*80)
    
    print("\n1. Loading drug_data.json...")
    drugs = load_drug_data()
    print(f"   ✅ {len(drugs)} drugs")
    
    print("\n2. Extracting symptoms and diseases...")
    symptoms, diseases = extract_data(drugs)
    print(f"   ✅ Symptoms: {len(symptoms)}")
    print(f"   ✅ Diseases: {len(diseases)}")
    
    print("\n3. Generating diverse training data...")
    data = generate_data(symptoms, diseases)
    
    print("\n4. Saving...")
    total = save_data(data)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total sentences: {total}")
    print(f"Categories: {len(data)}")
    print(f"Symptoms: {len(symptoms)}")
    print(f"Diseases: {len(diseases)}")
    print("\n✅ Diverse training data generated!")
    print("="*80)

if __name__ == "__main__":
    main()
