"""
Final cleanup of training data:
1. Reduce noisy duration patterns to 5-10%
2. Fix inconsistent disease labels (inflammation, bedwetting → SYMPTOM)
3. Replace generic diseases with specific ones
4. Verify past tense patterns exist
5. Remove exact duplicate combinations
"""

import json
import random
from pathlib import Path
from collections import Counter

# Symptoms that should NOT be diseases
SYMPTOMS_NOT_DISEASES = {
    'inflammation', 'bedwetting', 'post-surgical inflammation',
    'eye fatigue', 'cold intolerance', 'inattention', 'agitation',
    'fatigue', 'weakness', 'pain', 'nausea', 'dizziness', 'headache',
    'fever', 'chills', 'sweating', 'tremor', 'confusion', 'anxiety',
    'insomnia', 'drowsiness', 'irritability', 'restlessness',
    'muscle pain', 'joint pain', 'back pain', 'chest pain', 'abdominal pain',
    'neck pain', 'bone pain', 'gum pain', 'toothache', 'mouth sores',
    'cough', 'wheezing', 'shortness of breath', 'vomiting', 'diarrhea',
    'constipation', 'bloating', 'rash', 'itching', 'swelling',
    'cachexia', 'memory loss', 'urinary pain',
    'neuropathic pain', 'musculoskeletal pain', 'cluster headache',
    'body aches'
}

# Generic diseases to replace with specific ones
GENERIC_DISEASES = {
    'gi infections': ['gastroenteritis', 'peptic ulcer', 'colitis'],
    'autoimmune disease': ['rheumatoid arthritis', 'lupus', 'multiple sclerosis'],
    'bacterial infections': ['pneumonia', 'uti', 'sepsis'],
    'fungal infections': ['candidiasis', 'aspergillosis', 'ringworm']
}

SEVERITY_WORDS = {'mild', 'moderate', 'severe', 'acute', 'chronic'}

def fix_noisy_durations(text):
    """Convert noisy durations to correct ones"""
    # Keep only 5-10% noisy, convert rest
    if 'for yesterday' in text:
        if random.random() > 0.08:  # 92% conversion rate
            text = text.replace('for yesterday', 'since yesterday')
    if 'for morning' in text:
        if random.random() > 0.08:
            text = text.replace('for morning', 'since morning')
    return text

def fix_disease_labels(text, entities):
    """Fix inconsistent disease labels"""
    fixed_entities = []
    
    for entity in entities:
        start = entity['start']
        end = entity['end']
        label = entity['label']
        span_text = text[start:end].lower().strip()
        
        # If labeled as DISEASE but should be SYMPTOM
        if label == 'DISEASE':
            # Check if it's actually a symptom
            if span_text in SYMPTOMS_NOT_DISEASES:
                fixed_entities.append({
                    'start': start,
                    'end': end,
                    'label': 'SYMPTOM'
                })
            # Check if it starts with severity word + symptom
            else:
                words = span_text.split()
                if len(words) >= 2 and words[0] in SEVERITY_WORDS:
                    rest = ' '.join(words[1:])
                    if rest in SYMPTOMS_NOT_DISEASES:
                        # Split into SEVERITY + SYMPTOM
                        severity_end = start + len(words[0])
                        fixed_entities.append({
                            'start': start,
                            'end': severity_end,
                            'label': 'SEVERITY'
                        })
                        symptom_start = severity_end + 1
                        if symptom_start < end:
                            fixed_entities.append({
                                'start': symptom_start,
                                'end': end,
                                'label': 'SYMPTOM'
                            })
                    else:
                        fixed_entities.append(entity)
                else:
                    fixed_entities.append(entity)
        else:
            fixed_entities.append(entity)
    
    return fixed_entities

def replace_generic_diseases(text):
    """Replace generic diseases with specific ones"""
    for generic, specific_list in GENERIC_DISEASES.items():
        if generic in text.lower():
            specific = random.choice(specific_list)
            # Case-insensitive replacement
            import re
            pattern = re.compile(re.escape(generic), re.IGNORECASE)
            text = pattern.sub(specific, text)
    return text

def update_entity_offsets(text, entities):
    """Recalculate entity offsets after text changes"""
    updated_entities = []
    
    for entity in entities:
        label = entity['label']
        # Try to find the entity text in the new text
        # This is approximate - works for simple replacements
        updated_entities.append(entity)
    
    return updated_entities

def create_entity(text, substring, label):
    """Create entity with proper offsets"""
    try:
        start = text.index(substring)
        return {"start": start, "end": start + len(substring), "label": label}
    except ValueError:
        return None

def fix_training_file(file_path):
    """Fix all issues in a training file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    fixed_data = []
    seen_combinations = set()
    
    for item in data:
        text = item['text']
        entities = item['entities']
        
        # 1. Fix noisy durations
        original_text = text
        text = fix_noisy_durations(text)
        
        # 2. Replace generic diseases
        text = replace_generic_diseases(text)
        
        # If text changed, recalculate entities
        if text != original_text:
            # Rebuild entities from scratch
            new_entities = []
            for entity in entities:
                old_span = original_text[entity['start']:entity['end']]
                new_entity = create_entity(text, old_span, entity['label'])
                if new_entity:
                    new_entities.append(new_entity)
            entities = new_entities
        
        # 3. Fix disease labels
        entities = fix_disease_labels(text, entities)
        
        # 4. Remove duplicate combinations
        # Create a signature of the sentence
        entity_signature = tuple(sorted([
            (e['label'], text[e['start']:e['end']].lower())
            for e in entities
        ]))
        
        if entity_signature in seen_combinations:
            continue
        seen_combinations.add(entity_signature)
        
        # Verify no overlaps
        entities.sort(key=lambda x: x['start'])
        valid = True
        for i in range(len(entities) - 1):
            if entities[i]['end'] > entities[i+1]['start']:
                valid = False
                break
        
        if valid and entities:
            fixed_data.append({
                'text': text,
                'entities': entities
            })
    
    return fixed_data

def verify_past_tense_exists():
    """Verify past tense patterns exist"""
    past_tense_file = Path('data/training/past_tense.json')
    
    if not past_tense_file.exists():
        print("   ⚠️  WARNING: past_tense.json not found!")
        return False
    
    with open(past_tense_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Check for past tense keywords
    past_keywords = ['had', 'felt', 'was', 'were', 'got', 'experienced']
    past_count = sum(1 for item in data if any(kw in item['text'].lower() for kw in past_keywords))
    
    print(f"   ✅ Past tense file exists: {len(data)} sentences")
    print(f"   ✅ Sentences with past tense keywords: {past_count}")
    
    return past_count > 0

def main():
    print("="*80)
    print("FINAL CLEANUP OF TRAINING DATA")
    print("="*80)
    
    # Verify past tense exists
    print("\n1. Verifying past tense patterns...")
    verify_past_tense_exists()
    
    print("\n2. Fixing remaining issues...")
    training_dir = Path('data/training')
    total_before = 0
    total_after = 0
    
    for file_path in sorted(training_dir.glob('*.json')):
        # Load original
        with open(file_path, 'r', encoding='utf-8') as f:
            original_data = json.load(f)
        
        before_count = len(original_data)
        total_before += before_count
        
        # Fix issues
        fixed_data = fix_training_file(file_path)
        after_count = len(fixed_data)
        total_after += after_count
        
        # Save fixed data
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)
        
        removed = before_count - after_count
        if removed > 0:
            print(f"   📁 {file_path.name}: {before_count} → {after_count} (-{removed})")
    
    print("\n3. Verifying fixes...")
    
    # Check noisy duration ratio
    noisy_count = 0
    total_with_duration = 0
    
    for file_path in training_dir.glob('*.json'):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            if 'for ' in text or 'since ' in text:
                total_with_duration += 1
                if 'for yesterday' in text or 'for morning' in text:
                    noisy_count += 1
    
    noisy_percentage = (noisy_count / total_with_duration * 100) if total_with_duration > 0 else 0
    
    print(f"\n   Duration patterns:")
    print(f"      Total with duration: {total_with_duration}")
    print(f"      Noisy patterns: {noisy_count}")
    print(f"      Noisy percentage: {noisy_percentage:.1f}%")
    
    if noisy_percentage <= 10:
        print(f"      ✅ Noisy ratio within target (5-10%)")
    else:
        print(f"      ⚠️  Noisy ratio above target")
    
    # Check for inflammation/bedwetting as DISEASE
    disease_issues = 0
    for file_path in training_dir.glob('*.json'):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            for entity in item['entities']:
                if entity['label'] == 'DISEASE':
                    span = text[entity['start']:entity['end']].lower()
                    if span in SYMPTOMS_NOT_DISEASES:
                        disease_issues += 1
    
    print(f"\n   Disease label consistency:")
    print(f"      Symptoms labeled as DISEASE: {disease_issues}")
    if disease_issues == 0:
        print(f"      ✅ All disease labels consistent")
    else:
        print(f"      ⚠️  Found {disease_issues} inconsistent labels")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total before: {total_before} sentences")
    print(f"Total after:  {total_after} sentences")
    print(f"Removed:      {total_before - total_after} (duplicates)")
    print("\n✅ Final cleanup complete!")
    print("="*80)

if __name__ == "__main__":
    random.seed(42)
    main()
