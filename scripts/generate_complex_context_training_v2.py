"""
Generate Complex Context Training Data - V2
Fixed: No overlaps, no duplicates, no repeated words, proper word boundaries
"""

import json
import random
from pathlib import Path

# ============================================================================
# DATA SOURCES
# ============================================================================

SYMPTOMS = [
    "fever", "headache", "cough", "nausea", "vomiting", "dizziness", 
    "fatigue", "weakness", "chest pain", "stomach pain", 
    "back pain", "joint pain", "abdominal pain", "muscle pain",
    "sore throat", "body aches", "chills", "sweating", "shortness of breath",
    "difficulty breathing", "wheezing", "runny nose", "congestion",
    "diarrhea", "constipation", "bloating", "cramps", "swelling",
    "rash", "itching", "sneezing", "watery eyes", "blurred vision",
    "ear pain", "toothache", "neck pain", "shoulder pain", "leg pain",
    "numbness", "tingling", "tremors", "stiffness", "cold", "insomnia"
]

DISEASES = [
    "diabetes", "hypertension", "asthma", "pneumonia", "bronchitis",
    "migraine", "arthritis", "osteoporosis", "anemia", "thyroid disorder",
    "heart disease", "kidney disease", "liver disease", "cancer",
    "stroke", "epilepsy", "depression", "anxiety disorder", "copd", "tuberculosis"
]

SEVERITIES = [
    "mild", "moderate", "severe", "acute", "chronic", 
    "very severe", "slight", "extreme", "intense"
]

DURATIONS = [
    "for 1 day", "for 2 days", "for 3 days", "for 5 days", "for a week",
    "for 2 weeks", "for 1 month", "for 2 hours", "for 3 hours",
    "since yesterday", "since morning", "since last night", "since last week",
    "since monday", "since tuesday", "for the past week", "for the past month"
]

TIME_WORDS = ["yesterday", "today", "tonight"]

FILLERS = [
    "suffering from", "experiencing", "having", "dealing with",
    "complaining of", "presenting with"
]

SUBJECTS = ["i", "patient", "he", "she", "person"]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def find_word_boundaries(text, word):
    """
    Find word with proper boundaries (not substring)
    Returns (start, end) or None
    """
    import re
    # Escape special regex characters
    escaped = re.escape(word)
    # Match whole word/phrase
    pattern = r'\b' + escaped + r'\b'
    match = re.search(pattern, text)
    if match:
        return match.start(), match.end()
    return None

def has_overlap(entities):
    """Check if any entities overlap"""
    for i, (s1, e1, _) in enumerate(entities):
        for s2, e2, _ in entities[i+1:]:
            # Check overlap
            if not (e1 <= s2 or e2 <= s1):
                return True
    return False

def remove_overlaps(entities):
    """Remove overlapping entities, keep longer ones"""
    if not entities:
        return []
    
    # Sort by start position
    sorted_entities = sorted(entities, key=lambda x: (x[0], -(x[1]-x[0])))
    
    result = []
    for entity in sorted_entities:
        start, end, label = entity
        
        # Check if overlaps with any in result
        overlaps = False
        for r_start, r_end, _ in result:
            if not (end <= r_start or start >= r_end):
                overlaps = True
                break
        
        if not overlaps:
            result.append(entity)
    
    # Sort by start position again
    result.sort(key=lambda x: x[0])
    return result

def verify_extraction(text, entities):
    """Verify all entities extract correctly"""
    for start, end, label in entities:
        extracted = text[start:end]
        if not extracted.strip() or extracted != extracted.strip():
            return False
    return True

# ============================================================================
# PATTERN GENERATORS
# ============================================================================

def generate_filler_patterns(count=100):
    """Generate: suffering from mild chest pain"""
    examples = []
    
    for _ in range(count):
        filler = random.choice(FILLERS)
        symptom = random.choice(SYMPTOMS)
        
        # 50% chance of severity
        if random.random() > 0.5:
            severity = random.choice(SEVERITIES)
            text = f"{filler} {severity} {symptom}"
        else:
            text = f"{filler} {symptom}"
        
        # Extract entities with word boundaries
        entities = []
        
        # Find severity
        if 'severity' in locals():
            pos = find_word_boundaries(text, severity)
            if pos:
                entities.append([pos[0], pos[1], "SEVERITY"])
        
        # Find symptom
        pos = find_word_boundaries(text, symptom)
        if pos:
            entities.append([pos[0], pos[1], "SYMPTOM"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_tense_transitions(count=100):
    """Generate: i had nausea yesterday but now vomiting"""
    examples = []
    
    patterns = [
        ("i had {s1} {t1} but now {s2}", ["s1", "t1", "s2"]),
        ("had {s1} {t1} now {s2}", ["s1", "t1", "s2"]),
        ("no {s1} but now {s2}", ["s1", "s2"]),
    ]
    
    attempts = 0
    while len(examples) < count and attempts < count * 3:
        attempts += 1
        
        pattern_text, vars_list = random.choice(patterns)
        
        # Pick different symptoms
        s1 = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        while s1 == s2:
            s2 = random.choice(SYMPTOMS)
        
        t1 = random.choice(TIME_WORDS[:2])
        
        text = pattern_text.format(s1=s1, s2=s2, t1=t1)
        
        # Extract entities
        entities = []
        
        # Find first symptom
        pos = find_word_boundaries(text, s1)
        if pos:
            entities.append([pos[0], pos[1], "SYMPTOM"])
        
        # Find time word
        if "t1" in vars_list:
            pos = find_word_boundaries(text, t1)
            if pos:
                entities.append([pos[0], pos[1], "DURATION"])
        
        # Find second symptom
        pos = find_word_boundaries(text, s2)
        if pos:
            entities.append([pos[0], pos[1], "SYMPTOM"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_multiple_symptoms(count=100):
    """Generate: body aches and fatigue"""
    examples = []
    
    attempts = 0
    while len(examples) < count and attempts < count * 3:
        attempts += 1
        
        s1 = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        
        # Ensure different symptoms
        while s1 == s2 or s1 in s2 or s2 in s1:
            s2 = random.choice(SYMPTOMS)
        
        conj = random.choice(["and", "or", "with"])
        text = f"{s1} {conj} {s2}"
        
        # Extract entities
        entities = []
        
        pos1 = find_word_boundaries(text, s1)
        if pos1:
            entities.append([pos1[0], pos1[1], "SYMPTOM"])
        
        pos2 = find_word_boundaries(text, s2)
        if pos2:
            entities.append([pos2[0], pos2[1], "SYMPTOM"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if len(entities) == 2 and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_complete_durations(count=100):
    """Generate: acute chest pain for 1 day"""
    examples = []
    
    for _ in range(count):
        symptom = random.choice(SYMPTOMS)
        duration = random.choice(DURATIONS)
        
        # 70% chance of severity
        if random.random() > 0.3:
            severity = random.choice(SEVERITIES)
            text = f"{severity} {symptom} {duration}"
        else:
            text = f"{symptom} {duration}"
        
        # Extract entities
        entities = []
        
        if 'severity' in locals():
            pos = find_word_boundaries(text, severity)
            if pos:
                entities.append([pos[0], pos[1], "SEVERITY"])
        
        pos = find_word_boundaries(text, symptom)
        if pos:
            entities.append([pos[0], pos[1], "SYMPTOM"])
        
        pos = find_word_boundaries(text, duration)
        if pos:
            entities.append([pos[0], pos[1], "DURATION"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_subject_variations(count=50):
    """Generate: he has diabetes with fatigue"""
    examples = []
    
    patterns = [
        ("{subj} has {disease}", ["disease"]),
        ("{subj} has {disease} with {symptom}", ["disease", "symptom"]),
        ("{subj} diagnosed with {disease}", ["disease"]),
    ]
    
    attempts = 0
    while len(examples) < count and attempts < count * 3:
        attempts += 1
        
        pattern_text, vars_list = random.choice(patterns)
        subj = random.choice(SUBJECTS)
        disease = random.choice(DISEASES)
        symptom = random.choice(SYMPTOMS)
        
        text = pattern_text.format(subj=subj, disease=disease, symptom=symptom)
        
        # Extract entities
        entities = []
        
        pos = find_word_boundaries(text, disease)
        if pos:
            entities.append([pos[0], pos[1], "DISEASE"])
        
        if "symptom" in vars_list:
            pos = find_word_boundaries(text, symptom)
            if pos:
                entities.append([pos[0], pos[1], "SYMPTOM"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_severity_comparisons(count=50):
    """Generate: mild cough yesterday but severe today"""
    examples = []
    
    attempts = 0
    while len(examples) < count and attempts < count * 3:
        attempts += 1
        
        sev1 = random.choice(SEVERITIES[:5])
        sev2 = random.choice(SEVERITIES[:5])
        symptom = random.choice(SYMPTOMS)
        t1 = random.choice(TIME_WORDS[:2])
        t2 = random.choice(TIME_WORDS[1:])
        
        # Ensure different time words
        while t1 == t2:
            t2 = random.choice(TIME_WORDS[1:])
        
        text = f"{sev1} {symptom} {t1} but {sev2} {t2}"
        
        # Extract entities
        entities = []
        
        pos = find_word_boundaries(text, sev1)
        if pos:
            entities.append([pos[0], pos[1], "SEVERITY"])
        
        pos = find_word_boundaries(text, symptom)
        if pos:
            entities.append([pos[0], pos[1], "SYMPTOM"])
        
        pos = find_word_boundaries(text, t1)
        if pos:
            entities.append([pos[0], pos[1], "DURATION"])
        
        pos = find_word_boundaries(text, sev2)
        if pos:
            entities.append([pos[0], pos[1], "SEVERITY"])
        
        pos = find_word_boundaries(text, t2)
        if pos:
            entities.append([pos[0], pos[1], "DURATION"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

def generate_complex_combinations(count=100):
    """Generate complex patterns"""
    examples = []
    
    patterns = [
        ("{sev} {s1} and {s2}", ["sev", "s1", "s2"]),
        ("{s1} and {s2} {dur}", ["s1", "s2", "dur"]),
        ("{sev} {s1} {dur}", ["sev", "s1", "dur"]),
    ]
    
    attempts = 0
    while len(examples) < count and attempts < count * 3:
        attempts += 1
        
        pattern_text, vars_list = random.choice(patterns)
        
        s1 = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        while s1 == s2 or s1 in s2 or s2 in s1:
            s2 = random.choice(SYMPTOMS)
        
        sev = random.choice(SEVERITIES)
        dur = random.choice(DURATIONS)
        
        text = pattern_text.format(s1=s1, s2=s2, sev=sev, dur=dur)
        
        # Extract entities
        entities = []
        
        if "sev" in vars_list:
            pos = find_word_boundaries(text, sev)
            if pos:
                entities.append([pos[0], pos[1], "SEVERITY"])
        
        if "s1" in vars_list:
            pos = find_word_boundaries(text, s1)
            if pos:
                entities.append([pos[0], pos[1], "SYMPTOM"])
        
        if "s2" in vars_list:
            pos = find_word_boundaries(text, s2)
            if pos:
                entities.append([pos[0], pos[1], "SYMPTOM"])
        
        if "dur" in vars_list:
            pos = find_word_boundaries(text, dur)
            if pos:
                entities.append([pos[0], pos[1], "DURATION"])
        
        # Remove overlaps and verify
        entities = remove_overlaps(entities)
        
        if entities and verify_extraction(text, entities) and not has_overlap(entities):
            examples.append({"text": text, "entities": entities})
    
    return examples

# ============================================================================
# MAIN GENERATION
# ============================================================================

def generate_all():
    """Generate all training examples"""
    print("=" * 80)
    print("GENERATING COMPLEX CONTEXT TRAINING DATA V2")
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
    """Verify all examples"""
    print("\n" + "=" * 80)
    print("VERIFYING DATA QUALITY...")
    print("=" * 80)
    
    errors = []
    
    for i, item in enumerate(examples, 1):
        text = item['text']
        entities = item['entities']
        
        # Check for overlaps
        if has_overlap(entities):
            errors.append(f"Example {i}: Overlapping entities in '{text}'")
        
        # Check extraction
        for start, end, label in entities:
            extracted = text[start:end]
            if not extracted.strip() or extracted != extracted.strip():
                errors.append(f"Example {i}: Bad extraction '{extracted}' at [{start}, {end}]")
        
        # Check for repeated words
        words = text.split()
        for j in range(len(words) - 1):
            if words[j] == words[j+1]:
                errors.append(f"Example {i}: Repeated word '{words[j]}' in '{text}'")
    
    if errors:
        print(f"\n❌ FOUND {len(errors)} ERRORS:")
        for error in errors[:20]:
            print(f"   {error}")
        return False
    else:
        print("\n✅ ALL CHECKS PASSED!")
        print("   - No overlapping entities")
        print("   - No repeated words")
        print("   - All extractions valid")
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
