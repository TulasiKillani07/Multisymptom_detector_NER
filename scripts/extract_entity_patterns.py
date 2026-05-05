"""
Extract entity patterns from training data for Entity Ruler
Rules:
- Frequency threshold: ≥ 5 occurrences
- Smart filtering: single-word or short consistent phrases only
"""

import json
from pathlib import Path
from collections import Counter

def is_good_pattern(text):
    """
    Check if entity text is good for Entity Ruler
    
    Good:
    - Single word: "fever", "diabetes"
    - Short consistent phrases: "chest pain", "back pain"
    
    Bad:
    - Long phrases: "difficulty breathing since yesterday"
    - Contains filler words: "suffering from", "having"
    - Too specific/rare
    """
    # Remove extra spaces
    text = text.strip()
    
    # Filler words to avoid
    filler_words = ["suffering", "experiencing", "having", "dealing", "complaining", "presenting"]
    if any(filler in text.lower() for filler in filler_words):
        return False
    
    # Max 3 words for symptoms/diseases
    word_count = len(text.split())
    if word_count > 3:
        return False
    
    # Avoid phrases with "of", "the", "a", "an" (usually too specific)
    avoid_words = [" of ", " the ", " a ", " an "]
    if any(word in text.lower() for word in avoid_words):
        return False
    
    return True

def extract_patterns():
    """Extract patterns from all training files"""
    
    files = [
        "data/training/final_training_data.json",
        "data/training/natural_language_data.json",
        "data/training/complex_context_training.json"
    ]
    
    print("=" * 80)
    print("EXTRACTING ENTITY PATTERNS FROM TRAINING DATA")
    print("=" * 80)
    
    # Counters for each entity type
    disease_counter = Counter()
    symptom_counter = Counter()
    severity_counter = Counter()
    duration_counter = Counter()
    
    total_examples = 0
    
    for filepath in files:
        print(f"\n📁 Processing: {Path(filepath).name}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"   Examples: {len(data)}")
        total_examples += len(data)
        
        for item in data:
            text = item['text']
            entities = item['entities']
            
            for start, end, label in entities:
                entity_text = text[start:end].strip()
                
                if label == "DISEASE":
                    disease_counter[entity_text] += 1
                elif label == "SYMPTOM":
                    symptom_counter[entity_text] += 1
                elif label == "SEVERITY":
                    severity_counter[entity_text] += 1
                elif label == "DURATION":
                    duration_counter[entity_text] += 1
    
    print(f"\n✅ Total examples processed: {total_examples}")
    
    # Filter by frequency and quality
    FREQ_THRESHOLD = 5
    
    print(f"\n{'='*80}")
    print(f"FILTERING (threshold: ≥{FREQ_THRESHOLD} occurrences)")
    print(f"{'='*80}")
    
    # Filter diseases
    diseases_filtered = {
        text: count for text, count in disease_counter.items()
        if count >= FREQ_THRESHOLD and is_good_pattern(text)
    }
    
    # Filter symptoms
    symptoms_filtered = {
        text: count for text, count in symptom_counter.items()
        if count >= FREQ_THRESHOLD and is_good_pattern(text)
    }
    
    # Severity - keep all (fixed vocabulary)
    severities_filtered = dict(severity_counter)
    
    # Duration - keep common ones
    durations_filtered = {
        text: count for text, count in duration_counter.items()
        if count >= FREQ_THRESHOLD
    }
    
    # Print results
    print(f"\n📊 DISEASES:")
    print(f"   Total unique: {len(disease_counter)}")
    print(f"   After filtering: {len(diseases_filtered)}")
    print(f"   Top 10:")
    for text, count in sorted(diseases_filtered.items(), key=lambda x: -x[1])[:10]:
        print(f"      {count:4d}x  {text}")
    
    print(f"\n📊 SYMPTOMS:")
    print(f"   Total unique: {len(symptom_counter)}")
    print(f"   After filtering: {len(symptoms_filtered)}")
    print(f"   Top 10:")
    for text, count in sorted(symptoms_filtered.items(), key=lambda x: -x[1])[:10]:
        print(f"      {count:4d}x  {text}")
    
    print(f"\n📊 SEVERITIES:")
    print(f"   Total unique: {len(severities_filtered)}")
    for text, count in sorted(severities_filtered.items(), key=lambda x: -x[1]):
        print(f"      {count:4d}x  {text}")
    
    print(f"\n📊 DURATIONS:")
    print(f"   Total unique: {len(duration_counter)}")
    print(f"   After filtering: {len(durations_filtered)}")
    print(f"   Top 10:")
    for text, count in sorted(durations_filtered.items(), key=lambda x: -x[1])[:10]:
        print(f"      {count:4d}x  {text}")
    
    # Save patterns
    patterns = {
        "diseases": list(diseases_filtered.keys()),
        "symptoms": list(symptoms_filtered.keys()),
        "severities": list(severities_filtered.keys()),
        "durations": list(durations_filtered.keys()),
        "metadata": {
            "frequency_threshold": FREQ_THRESHOLD,
            "total_examples": total_examples,
            "counts": {
                "diseases": len(diseases_filtered),
                "symptoms": len(symptoms_filtered),
                "severities": len(severities_filtered),
                "durations": len(durations_filtered)
            }
        }
    }
    
    output_file = Path("patterns/entity_ruler_patterns.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(patterns, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*80}")
    print(f"✅ Patterns saved to: {output_file}")
    print(f"{'='*80}")
    
    return patterns

if __name__ == "__main__":
    extract_patterns()
