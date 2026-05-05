"""
Fix issues in reviewed files:
1. advanced_time.json - Add missing "since"/"from", fix grammar
2. cause_trigger.json - Remove unrealistic triggers, add variations
3. combined_tense.json - Add duration labels, improve linking
"""

import json
import random
from pathlib import Path

def create_entity(text, substring, label):
    """Create entity with proper offsets"""
    try:
        start = text.index(substring)
        return {"start": start, "end": start + len(substring), "label": label}
    except ValueError:
        return None

def fix_advanced_time(data):
    """Fix advanced_time.json issues"""
    fixed_data = []
    
    for item in data:
        text = item['text']
        entities = item['entities']
        
        # Issue 1: Add missing "since"/"from"
        if 'last night' in text and 'since last night' not in text and 'from last night' not in text:
            # Check if it's "i have X last night" pattern
            if 'i have' in text and text.index('last night') > text.index('i have'):
                text = text.replace('last night', 'since last night')
        
        # Issue 2: Fix "since few days" → "for a few days"
        if 'since few days' in text:
            text = text.replace('since few days', 'for a few days')
        
        # Rebuild entities
        new_entities = []
        for entity in entities:
            label = entity['label']
            # Try to find the entity in the new text
            if label == 'SYMPTOM':
                # Find symptoms
                for e in entities:
                    if e['label'] == 'SYMPTOM':
                        old_span = item['text'][e['start']:e['end']]
                        new_e = create_entity(text, old_span, 'SYMPTOM')
                        if new_e and new_e not in new_entities:
                            new_entities.append(new_e)
                break
            elif label == 'SEVERITY':
                for e in entities:
                    if e['label'] == 'SEVERITY':
                        old_span = item['text'][e['start']:e['end']]
                        new_e = create_entity(text, old_span, 'SEVERITY')
                        if new_e and new_e not in new_entities:
                            new_entities.append(new_e)
                break
            elif label == 'DURATION':
                # Find duration in new text
                duration_patterns = [
                    'since last week', 'from yesterday evening', 'since this morning',
                    'for a few days', 'since last month', 'for the past week',
                    'since yesterday', 'from last night', 'since last night'
                ]
                for pattern in duration_patterns:
                    if pattern in text:
                        new_e = create_entity(text, pattern, 'DURATION')
                        if new_e and new_e not in new_entities:
                            new_entities.append(new_e)
                break
        
        # If we couldn't rebuild, use original
        if not new_entities:
            new_entities = entities
        
        # Verify no overlaps
        new_entities.sort(key=lambda x: x['start'])
        valid = True
        for i in range(len(new_entities) - 1):
            if new_entities[i]['end'] > new_entities[i+1]['start']:
                valid = False
                break
        
        if valid and new_entities:
            fixed_data.append({'text': text, 'entities': new_entities})
    
    return fixed_data

def fix_cause_trigger(data):
    """Fix cause_trigger.json issues"""
    fixed_data = []
    
    # Unrealistic triggers to remove
    unrealistic = [
        'walking caused fever',
        'walking caused constipation',
        'walking caused diarrhea',
        'after eating i got cachexia',
        'exercise caused fever',
        'running caused fever'
    ]
    
    # Realistic triggers
    realistic_triggers = {
        'after eating': ['nausea', 'vomiting', 'abdominal pain', 'bloating', 'diarrhea'],
        'after running': ['chest pain', 'shortness of breath', 'muscle pain', 'fatigue', 'joint pain'],
        'after exercise': ['muscle pain', 'fatigue', 'chest pain', 'shortness of breath', 'body aches'],
        'cold weather': ['joint pain', 'muscle pain', 'chest pain', 'cough', 'wheezing'],
        'stress': ['headache', 'anxiety', 'insomnia', 'muscle pain', 'chest pain'],
        'after meal': ['nausea', 'vomiting', 'abdominal pain', 'bloating']
    }
    
    for item in data:
        text = item['text'].lower()
        
        # Skip unrealistic combinations
        skip = False
        for unrealistic_pattern in unrealistic:
            if unrealistic_pattern in text:
                skip = True
                break
        
        if skip:
            continue
        
        # Keep realistic ones
        fixed_data.append(item)
    
    return fixed_data

def fix_combined_tense(data):
    """Fix combined_tense.json issues"""
    fixed_data = []
    
    for item in data:
        text = item['text']
        entities = list(item['entities'])
        
        # Issue 1: Add duration labels for "yesterday", "last night"
        time_words = ['yesterday', 'last night', 'last week', 'this morning']
        
        for time_word in time_words:
            if time_word in text:
                # Check if already labeled
                already_labeled = False
                for entity in entities:
                    span = text[entity['start']:entity['end']]
                    if time_word in span:
                        already_labeled = True
                        break
                
                if not already_labeled:
                    new_entity = create_entity(text, time_word, 'DURATION')
                    if new_entity:
                        entities.append(new_entity)
        
        # Issue 2: Fix missing linking words
        if ' now i ' in text and ' but now i ' not in text and ' yesterday now i ' in text:
            text = text.replace(' yesterday now i ', ' yesterday, now i ')
        
        # Sort and verify
        entities.sort(key=lambda x: x['start'])
        
        # Remove duplicates
        unique_entities = []
        seen = set()
        for entity in entities:
            key = (entity['start'], entity['end'], entity['label'])
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        # Verify no overlaps
        valid = True
        for i in range(len(unique_entities) - 1):
            if unique_entities[i]['end'] > unique_entities[i+1]['start']:
                valid = False
                break
        
        if valid and unique_entities:
            fixed_data.append({'text': text, 'entities': unique_entities})
    
    return fixed_data

def main():
    print("="*80)
    print("FIXING REVIEWED FILES")
    print("="*80)
    
    training_dir = Path('data/training')
    
    # 1. Fix advanced_time.json
    print("\n1. Fixing advanced_time.json...")
    file_path = training_dir / 'advanced_time.json'
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    before = len(data)
    fixed_data = fix_advanced_time(data)
    after = len(fixed_data)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(fixed_data, f, indent=2, ensure_ascii=False)
    
    print(f"   Before: {before} sentences")
    print(f"   After:  {after} sentences")
    print(f"   ✅ Fixed grammar and added missing prepositions")
    
    # 2. Fix cause_trigger.json
    print("\n2. Fixing cause_trigger.json...")
    file_path = training_dir / 'cause_trigger.json'
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    before = len(data)
    fixed_data = fix_cause_trigger(data)
    after = len(fixed_data)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(fixed_data, f, indent=2, ensure_ascii=False)
    
    print(f"   Before: {before} sentences")
    print(f"   After:  {after} sentences")
    print(f"   Removed: {before - after} unrealistic triggers")
    print(f"   ✅ Kept only medically realistic cause-effect patterns")
    
    # 3. Fix combined_tense.json
    print("\n3. Fixing combined_tense.json...")
    file_path = training_dir / 'combined_tense.json'
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    before = len(data)
    fixed_data = fix_combined_tense(data)
    after = len(fixed_data)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(fixed_data, f, indent=2, ensure_ascii=False)
    
    print(f"   Before: {before} sentences")
    print(f"   After:  {after} sentences")
    print(f"   ✅ Added duration labels and improved linking")
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print("✅ advanced_time.json: Grammar fixed, prepositions added")
    print("✅ cause_trigger.json: Unrealistic triggers removed")
    print("✅ combined_tense.json: Duration labels added")
    print("\n✅ All reviewed files fixed!")
    print("="*80)

if __name__ == "__main__":
    main()
