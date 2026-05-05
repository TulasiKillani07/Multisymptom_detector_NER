"""
Generate Complex Context Training Data
Targets model weaknesses: filler words, tenses, multiple symptoms, complete durations
"""

import json
import random
from pathlib import Path

# ============================================================================
# DATA SOURCES
# ============================================================================

# Symptoms (common ones)
SYMPTOMS = [
    "fever", "headache", "cough", "nausea", "vomiting", "dizziness", 
    "fatigue", "weakness", "pain", "chest pain", "stomach pain", 
    "back pain", "joint pain", "abdominal pain", "muscle pain",
    "sore throat", "body aches", "chills", "sweating", "shortness of breath",
    "difficulty breathing", "wheezing", "runny nose", "congestion",
    "diarrhea", "constipation", "bloating", "cramps", "swelling",
    "rash", "itching", "sneezing", "watery eyes", "blurred vision",
    "ear pain", "toothache", "neck pain", "shoulder pain", "leg pain",
    "numbness", "tingling", "tremors", "stiffness", "cold", "insomnia"
]

# Diseases
DISEASES = [
    "diabetes", "hypertension", "asthma", "pneumonia", "bronchitis",
    "migraine", "arthritis", "osteoporosis", "anemia", "thyroid disorder",
    "heart disease", "kidney disease", "liver disease", "cancer",
    "stroke", "epilepsy", "parkinson disease", "alzheimer disease",
    "depression", "anxiety disorder", "copd", "tuberculosis"
]

# Severity levels
SEVERITIES = [
    "mild", "moderate", "severe", "acute", "chronic", 
    "very severe", "slight", "extreme", "intense", "sharp"
]

# Duration patterns
DURATIONS = [
    "for 1 day", "for 2 days", "for 3 days", "for 5 days", "for a week",
    "for 2 weeks", "for 1 month", "for 2 hours", "for 3 hours",
    "since yesterday", "since morning", "since last night", "since last week",
    "since monday", "since tuesday", "for the past week", "for the past month"
]

# Standalone time words
TIME_WORDS = ["yesterday", "today", "tonight", "now"]

# Filler phrases
FILLERS = [
    "suffering from", "experiencing", "having", "dealing with",
    "complaining of", "presenting with"
]

# Subject variations
SUBJECTS = [
    "i", "patient", "he", "she", "person", "individual"
]

# Conjunctions
CONJUNCTIONS = ["and", "or", "with"]

# ============================================================================
# PATTERN GENERATORS
# ============================================================================

def generate_filler_patterns(count=100):
    """Generate: suffering from mild chest pain"""
    examples = []
    
    for _ in range(count):
        filler = random.choice(FILLERS)
        severity = random.choice(SEVERITIES) if random.random() > 0.5 else None
        symptom = random.choice(SYMPTOMS)
        
        if severity:
            text = f"{filler} {severity} {symptom}"
            start_sev = len(filler) + 1
            end_sev = start_sev + len(severity)
            start_sym = end_sev + 1
            end_sym = start_sym + len(symptom)
            
            entities = [
                [start_sev, end_sev, "SEVERITY"],
                [start_sym, end_sym, "SYMPTOM"]
            ]
        else:
            text = f"{filler} {symptom}"
            start_sym = len(filler) + 1
            end_sym = start_sym + len(symptom)
            
            entities = [
                [start_sym, end_sym, "SYMPTOM"]
            ]
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_tense_transitions(count=100):
    """Generate: i had nausea yesterday but now vomiting"""
    examples = []
    
    patterns = [
        "i had {s1} {t1} but now {s2}",
        "had {s1} {t1} now {s2}",
        "i used to have {s1} but now {s2}",
        "{s1} {t1} but now {s2}",
        "no {s1} but now {s2}",
    ]
    
    for _ in range(count):
        pattern = random.choice(patterns)
        s1 = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        t1 = random.choice(TIME_WORDS[:2])  # yesterday, today
        
        text = pattern.format(s1=s1, s2=s2, t1=t1)
        
        # Find entities
        entities = []
        
        # First symptom
        idx1 = text.find(s1)
        if idx1 != -1:
            entities.append([idx1, idx1 + len(s1), "SYMPTOM"])
        
        # Time word
        idx_t = text.find(t1)
        if idx_t != -1:
            entities.append([idx_t, idx_t + len(t1), "DURATION"])
        
        # Second symptom
        idx2 = text.find(s2)
        if idx2 != -1:
            entities.append([idx2, idx2 + len(s2), "SYMPTOM"])
        
        # Sort by start position
        entities.sort(key=lambda x: x[0])
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_multiple_symptoms(count=100):
    """Generate: body aches and fatigue"""
    examples = []
    
    for _ in range(count):
        s1 = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        conj = random.choice(CONJUNCTIONS)
        
        # Avoid duplicates
        while s1 == s2:
            s2 = random.choice(SYMPTOMS)
        
        text = f"{s1} {conj} {s2}"
        
        idx1 = 0
        idx2 = len(s1) + len(conj) + 2
        
        entities = [
            [idx1, idx1 + len(s1), "SYMPTOM"],
            [idx2, idx2 + len(s2), "SYMPTOM"]
        ]
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_complete_durations(count=100):
    """Generate: acute chest pain for 1 day"""
    examples = []
    
    for _ in range(count):
        severity = random.choice(SEVERITIES) if random.random() > 0.3 else None
        symptom = random.choice(SYMPTOMS)
        duration = random.choice(DURATIONS)
        
        if severity:
            text = f"{severity} {symptom} {duration}"
            entities = [
                [0, len(severity), "SEVERITY"],
                [len(severity) + 1, len(severity) + 1 + len(symptom), "SYMPTOM"],
                [len(severity) + len(symptom) + 2, len(text), "DURATION"]
            ]
        else:
            text = f"{symptom} {duration}"
            entities = [
                [0, len(symptom), "SYMPTOM"],
                [len(symptom) + 1, len(text), "DURATION"]
            ]
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_subject_variations(count=50):
    """Generate: he has diabetes with fatigue"""
    examples = []
    
    patterns = [
        "{subj} has {disease}",
        "{subj} has {disease} with {symptom}",
        "{subj} diagnosed with {disease}",
    ]
    
    for _ in range(count):
        pattern = random.choice(patterns)
        subj = random.choice(SUBJECTS)
        disease = random.choice(DISEASES)
        symptom = random.choice(SYMPTOMS)
        
        text = pattern.format(subj=subj, disease=disease, symptom=symptom)
        
        # Find entities
        entities = []
        
        # Disease
        idx_d = text.find(disease)
        if idx_d != -1:
            entities.append([idx_d, idx_d + len(disease), "DISEASE"])
        
        # Symptom (if present)
        idx_s = text.find(symptom)
        if idx_s != -1:
            entities.append([idx_s, idx_s + len(symptom), "SYMPTOM"])
        
        # Sort by start position
        entities.sort(key=lambda x: x[0])
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_severity_comparisons(count=50):
    """Generate: mild cough yesterday but severe today"""
    examples = []
    
    for _ in range(count):
        sev1 = random.choice(SEVERITIES[:5])  # mild, moderate, severe, acute, chronic
        sev2 = random.choice(SEVERITIES[:5])
        symptom = random.choice(SYMPTOMS)
        t1 = random.choice(TIME_WORDS[:2])
        t2 = random.choice(TIME_WORDS[1:3])
        
        text = f"{sev1} {symptom} {t1} but {sev2} {t2}"
        
        entities = [
            [0, len(sev1), "SEVERITY"],
            [len(sev1) + 1, len(sev1) + 1 + len(symptom), "SYMPTOM"],
            [len(sev1) + len(symptom) + 2, len(sev1) + len(symptom) + 2 + len(t1), "DURATION"],
            [text.find(sev2), text.find(sev2) + len(sev2), "SEVERITY"],
            [text.find(t2), text.find(t2) + len(t2), "DURATION"]
        ]
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_complex_combinations(count=100):
    """Generate complex real-world patterns"""
    examples = []
    
    patterns = [
        ("experiencing {s1} and {s2} for {dur}", ["SYMPTOM", "SYMPTOM", "DURATION"]),
        ("{sev} {s1} since {dur}", ["SEVERITY", "SYMPTOM", "DURATION"]),
        ("having {s1} with {s2}", ["SYMPTOM", "SYMPTOM"]),
        ("{subj} has {dis} with {s1} and {s2}", ["DISEASE", "SYMPTOM", "SYMPTOM"]),
        ("very {sev} {s1} for {dur}", ["SEVERITY", "SYMPTOM", "DURATION"]),
    ]
    
    for _ in range(count):
        pattern_text, _ = random.choice(patterns)
        
        # Fill in placeholders
        text = pattern_text.format(
            s1=random.choice(SYMPTOMS),
            s2=random.choice(SYMPTOMS),
            sev=random.choice(SEVERITIES[:5]),
            dur=random.choice(DURATIONS),
            dis=random.choice(DISEASES),
            subj=random.choice(SUBJECTS)
        )
        
        # Extract entities by searching
        entities = []
        
        for symptom in SYMPTOMS:
            idx = text.find(symptom)
            if idx != -1:
                entities.append([idx, idx + len(symptom), "SYMPTOM"])
        
        for disease in DISEASES:
            idx = text.find(disease)
            if idx != -1:
                entities.append([idx, idx + len(disease), "DISEASE"])
        
        for severity in SEVERITIES:
            idx = text.find(severity)
            if idx != -1:
                # Check if it's "very severe" or similar
                if idx > 0 and text[idx-5:idx].strip() == "very":
                    entities.append([idx-5, idx + len(severity), "SEVERITY"])
                else:
                    entities.append([idx, idx + len(severity), "SEVERITY"])
                break
        
        for duration in DURATIONS:
            idx = text.find(duration)
            if idx != -1:
                entities.append([idx, idx + len(duration), "DURATION"])
                break
        
        # Remove duplicates and sort
        entities = list({tuple(e): e for e in entities}.values())
        entities.sort(key=lambda x: x[0])
        
        if entities:  # Only add if we found entities
            examples.append({"text": text, "entities": entities})
    
    return examples

# ============================================================================
# MAIN GENERATION
# ============================================================================

def generate_all():
    """Generate all training examples"""
    print("=" * 80)
    print("GENERATING COMPLEX CONTEXT TRAINING DATA")
    print("=" * 80)
    
    all_examples = []
    
    print("\n1. Generating filler word patterns...")
    examples = generate_filler_patterns(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n2. Generating tense transitions...")
    examples = generate_tense_transitions(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n3. Generating multiple symptoms...")
    examples = generate_multiple_symptoms(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n4. Generating complete durations...")
    examples = generate_complete_durations(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n5. Generating subject variations...")
    examples = generate_subject_variations(50)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n6. Generating severity comparisons...")
    examples = generate_severity_comparisons(50)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n7. Generating complex combinations...")
    examples = generate_complex_combinations(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    # Shuffle
    random.shuffle(all_examples)
    
    print("\n" + "=" * 80)
    print(f"✅ TOTAL GENERATED: {len(all_examples)} examples")
    print("=" * 80)
    
    return all_examples

def verify_examples(examples):
    """Verify all examples have correct indices"""
    print("\n" + "=" * 80)
    print("VERIFYING INDICES...")
    print("=" * 80)
    
    errors = []
    
    for i, item in enumerate(examples, 1):
        text = item['text']
        entities = item['entities']
        
        for start, end, label in entities:
            extracted = text[start:end]
            
            if not extracted.strip():
                errors.append(f"Example {i}: Empty extraction at [{start}, {end}]")
            elif extracted != extracted.strip():
                errors.append(f"Example {i}: Whitespace in '{extracted}' at [{start}, {end}]")
    
    if errors:
        print(f"\n❌ FOUND {len(errors)} ERRORS:")
        for error in errors[:10]:  # Show first 10
            print(f"   {error}")
        return False
    else:
        print("\n✅ ALL INDICES VERIFIED - NO ERRORS!")
        return True

def save_data(examples, filename):
    """Save to JSON file"""
    output_path = Path("data/training") / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved to: {output_path}")
    print(f"   Total examples: {len(examples)}")

# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    # Generate
    examples = generate_all()
    
    # Verify
    if verify_examples(examples):
        # Save
        save_data(examples, "complex_context_training.json")
        
        print("\n" + "=" * 80)
        print("✅ GENERATION COMPLETE!")
        print("=" * 80)
    else:
        print("\n❌ VERIFICATION FAILED - NOT SAVING")
