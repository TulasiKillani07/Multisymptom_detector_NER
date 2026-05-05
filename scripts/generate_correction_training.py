"""
Generate correction training data for specific model issues
1. Context phrases (used to, getting, worse, better)
2. Complete duration spans (for the past X days)
3. Negative examples (what NOT to label)
"""

import json
import random
from pathlib import Path

# ============================================================================
# DATA SOURCES
# ============================================================================

SYMPTOMS = [
    "fever", "headache", "cough", "nausea", "vomiting", "dizziness", 
    "fatigue", "weakness", "chest pain", "stomach pain", "back pain",
    "sore throat", "body aches", "chills", "sweating", "shortness of breath"
]

DISEASES = [
    "diabetes", "hypertension", "asthma", "pneumonia", "bronchitis",
    "migraine", "arthritis", "depression", "anxiety disorder"
]

SEVERITIES = ["mild", "moderate", "severe", "acute", "chronic"]

# Context phrases that should NOT be labeled
CONTEXT_PHRASES = [
    "used to have", "used to", "getting", "feeling", "experiencing",
    "worse", "better", "improved", "worsened", "started", "began"
]

# ============================================================================
# PATTERN GENERATORS
# ============================================================================

def generate_context_phrase_examples(count=100):
    """
    Generate examples with context phrases that should NOT be labeled
    Example: "i used to have headache" → only label "headache"
    """
    examples = []
    
    patterns = [
        ("i used to have {s}", ["s"]),
        ("used to have {s}", ["s"]),
        ("getting {s}", ["s"]),
        ("feeling {s}", ["s"]),
        ("{s} getting worse", ["s"]),
        ("{s} getting better", ["s"]),
        ("symptoms worse today", []),  # NO entities
        ("feeling worse", []),  # NO entities
        ("getting better", []),  # NO entities
        ("i used to have {s} but now {s2}", ["s", "s2"]),
        ("{s} started yesterday", ["s", "yesterday"]),
        ("{s} began last week", ["s", "last week"]),
    ]
    
    for _ in range(count):
        pattern_text, entity_vars = random.choice(patterns)
        
        s = random.choice(SYMPTOMS)
        s2 = random.choice(SYMPTOMS)
        while s == s2:
            s2 = random.choice(SYMPTOMS)
        
        text = pattern_text.format(s=s, s2=s2)
        
        # Extract entities
        entities = []
        
        if "s" in entity_vars:
            idx = text.find(s)
            if idx != -1:
                entities.append([idx, idx + len(s), "SYMPTOM"])
        
        if "s2" in entity_vars:
            idx = text.find(s2)
            if idx != -1:
                entities.append([idx, idx + len(s2), "SYMPTOM"])
        
        # Add time words
        for time_word in ["yesterday", "last week", "last night", "today"]:
            if time_word in text:
                idx = text.find(time_word)
                if idx != -1:
                    entities.append([idx, idx + len(time_word), "DURATION"])
        
        # Sort by position
        entities.sort(key=lambda x: x[0])
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_complete_duration_spans(count=100):
    """
    Generate examples with complete duration spans
    Example: "for the past 3 days" → label entire span
    """
    examples = []
    
    # Complete duration patterns
    duration_patterns = [
        "for the past {n} days",
        "for the past {n} weeks",
        "for the past {n} months",
        "for the past week",
        "for the past month",
        "since the past {n} days",
        "over the past {n} days",
    ]
    
    patterns = [
        ("{sev} {s} {dur}", ["sev", "s", "dur"]),
        ("{s} {dur}", ["s", "dur"]),
        ("having {s} {dur}", ["s", "dur"]),
        ("{s} started {dur}", ["s", "dur"]),
    ]
    
    for _ in range(count):
        pattern_text, entity_vars = random.choice(patterns)
        
        s = random.choice(SYMPTOMS)
        sev = random.choice(SEVERITIES)
        
        # Pick a duration pattern
        dur_pattern = random.choice(duration_patterns)
        n = random.choice([1, 2, 3, 5, 7])
        dur = dur_pattern.format(n=n)
        
        text = pattern_text.format(s=s, sev=sev, dur=dur)
        
        # Extract entities
        entities = []
        
        if "sev" in entity_vars:
            idx = text.find(sev)
            if idx != -1:
                entities.append([idx, idx + len(sev), "SEVERITY"])
        
        if "s" in entity_vars:
            idx = text.find(s)
            if idx != -1:
                entities.append([idx, idx + len(s), "SYMPTOM"])
        
        if "dur" in entity_vars:
            idx = text.find(dur)
            if idx != -1:
                entities.append([idx, idx + len(dur), "DURATION"])
        
        # Sort by position
        entities.sort(key=lambda x: x[0])
        
        examples.append({"text": text, "entities": entities})
    
    return examples

def generate_negative_examples(count=50):
    """
    Generate negative examples - sentences with NO entities
    These teach the model what NOT to label
    """
    examples = []
    
    negative_patterns = [
        "feeling worse",
        "getting better",
        "symptoms worse",
        "condition improved",
        "much better now",
        "not feeling well",
        "feeling unwell",
        "not good",
        "feeling bad",
        "getting sick",
    ]
    
    for pattern in negative_patterns:
        examples.append({"text": pattern, "entities": []})
    
    # Add more variations
    for _ in range(count - len(negative_patterns)):
        pattern = random.choice([
            "feeling {adj}",
            "getting {adj}",
            "symptoms {adj}",
            "{adj} today",
        ])
        
        adj = random.choice(["worse", "better", "improved", "bad", "good"])
        text = pattern.format(adj=adj)
        
        examples.append({"text": text, "entities": []})
    
    return examples

def generate_worse_better_context(count=50):
    """
    Generate examples where "worse"/"better" appear but should NOT be labeled
    Example: "headache worse today" → label "headache" and "today", NOT "worse"
    """
    examples = []
    
    patterns = [
        ("{s} worse today", ["s", "today"]),
        ("{s} better today", ["s", "today"]),
        ("{s} getting worse", ["s"]),
        ("{s} getting better", ["s"]),
        ("{s} much worse", ["s"]),
        ("{s} much better", ["s"]),
        ("{s} worse since yesterday", ["s", "yesterday"]),
        ("{s} better since yesterday", ["s", "yesterday"]),
    ]
    
    for _ in range(count):
        pattern_text, entity_vars = random.choice(patterns)
        
        s = random.choice(SYMPTOMS)
        text = pattern_text.format(s=s)
        
        # Extract entities
        entities = []
        
        if "s" in entity_vars:
            idx = text.find(s)
            if idx != -1:
                entities.append([idx, idx + len(s), "SYMPTOM"])
        
        # Add time words
        for time_word in ["today", "yesterday", "last week"]:
            if time_word in text and time_word in entity_vars:
                idx = text.find(time_word)
                if idx != -1:
                    entities.append([idx, idx + len(time_word), "DURATION"])
        
        # Sort by position
        entities.sort(key=lambda x: x[0])
        
        examples.append({"text": text, "entities": entities})
    
    return examples

# ============================================================================
# MAIN GENERATION
# ============================================================================

def generate_all():
    """Generate all correction examples"""
    print("=" * 80)
    print("GENERATING CORRECTION TRAINING DATA")
    print("=" * 80)
    
    all_examples = []
    
    print("\n1. Context phrase examples (used to, getting, worse)...")
    examples = generate_context_phrase_examples(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n2. Complete duration spans (for the past X days)...")
    examples = generate_complete_duration_spans(100)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n3. Negative examples (what NOT to label)...")
    examples = generate_negative_examples(50)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    print("\n4. Worse/better context examples...")
    examples = generate_worse_better_context(50)
    all_examples.extend(examples)
    print(f"   ✅ Generated {len(examples)} examples")
    
    # Shuffle
    random.shuffle(all_examples)
    
    print("\n" + "=" * 80)
    print(f"✅ TOTAL GENERATED: {len(all_examples)} examples")
    print("=" * 80)
    
    return all_examples

def verify_examples(examples):
    """Verify examples"""
    print("\n" + "=" * 80)
    print("VERIFYING...")
    print("=" * 80)
    
    errors = []
    
    for i, item in enumerate(examples, 1):
        text = item['text']
        entities = item['entities']
        
        # Check extractions
        for start, end, label in entities:
            extracted = text[start:end]
            if not extracted.strip() or extracted != extracted.strip():
                errors.append(f"Example {i}: Bad extraction '{extracted}'")
        
        # Check for overlaps
        for j, (s1, e1, l1) in enumerate(entities):
            for s2, e2, l2 in entities[j+1:]:
                if not (e1 <= s2 or e2 <= s1):
                    errors.append(f"Example {i}: Overlap in '{text}'")
    
    if errors:
        print(f"\n❌ FOUND {len(errors)} ERRORS:")
        for error in errors[:10]:
            print(f"   {error}")
        return False
    else:
        print("\n✅ ALL CHECKS PASSED!")
        return True

def save_data(examples, filename):
    """Save to JSON file"""
    output_path = Path("data/training") / filename
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved to: {output_path}")
    print(f"   Total examples: {len(examples)}")

# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    examples = generate_all()
    
    if verify_examples(examples):
        save_data(examples, "correction_training.json")
        
        print("\n" + "=" * 80)
        print("✅ GENERATION COMPLETE!")
        print("=" * 80)
        print("\nNext: Retrain model with all 4 files:")
        print("  1. final_training_data.json (3,906)")
        print("  2. natural_language_data.json (1,839)")
        print("  3. complex_context_training.json (600)")
        print("  4. correction_training.json (300) ← NEW")
        print(f"\n  Total: ~6,645 examples")
    else:
        print("\n❌ VERIFICATION FAILED")
