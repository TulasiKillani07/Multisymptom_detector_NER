"""Fix remaining issues found in verification"""

import json
from pathlib import Path
from collections import defaultdict

def create_entity(text, substring, label):
    """Create entity with proper offsets"""
    try:
        start = text.index(substring)
        return {"start": start, "end": start + len(substring), "label": label}
    except ValueError:
        return None

def remove_duplicates(training_dir):
    """Remove duplicate sentences"""
    print("\n1. Removing duplicates...")
    
    seen_texts = set()
    removed_count = 0
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        unique_data = []
        for item in data:
            text = item['text']
            if text not in seen_texts:
                seen_texts.add(text)
                unique_data.append(item)
            else:
                removed_count += 1
        
        # Save if changed
        if len(unique_data) != len(data):
            with open(file, 'w', encoding='utf-8') as f:
                json.dump(unique_data, f, indent=2, ensure_ascii=False)
            print(f"   {file.stem}: removed {len(data) - len(unique_data)} duplicates")
    
    print(f"   ✅ Total duplicates removed: {removed_count}")

def fix_missing_labels(training_dir):
    """Fix missing severity labels"""
    print("\n2. Fixing missing labels...")
    
    severity_words = {'mild', 'moderate', 'severe', 'acute', 'chronic'}
    fixed_count = 0
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        fixed_data = []
        for item in data:
            text = item['text']
            entities = list(item['entities'])
            
            # Find unlabeled severity words
            text_lower = text.lower()
            words = text_lower.split()
            
            for i, word in enumerate(words):
                if word in severity_words:
                    # Check if already labeled
                    already_labeled = False
                    for entity in entities:
                        span = text[entity['start']:entity['end']].lower()
                        if word in span:
                            already_labeled = True
                            break
                    
                    if not already_labeled:
                        # Find the word in original text (case-sensitive)
                        import re
                        pattern = r'\b' + word + r'\b'
                        for match in re.finditer(pattern, text, re.IGNORECASE):
                            start = match.start()
                            end = match.end()
                            
                            # Check if this position is already labeled
                            position_labeled = False
                            for entity in entities:
                                if entity['start'] == start and entity['end'] == end:
                                    position_labeled = True
                                    break
                            
                            if not position_labeled:
                                entities.append({
                                    'start': start,
                                    'end': end,
                                    'label': 'SEVERITY'
                                })
                                fixed_count += 1
                                break
            
            # Sort and remove duplicates
            entities.sort(key=lambda x: x['start'])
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
        
        # Save
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)
    
    print(f"   ✅ Added {fixed_count} missing severity labels")

def main():
    print("="*80)
    print("FIXING REMAINING ISSUES")
    print("="*80)
    
    training_dir = Path('data/training')
    
    # Fix issues
    remove_duplicates(training_dir)
    fix_missing_labels(training_dir)
    
    # Get final count
    total = sum(len(json.load(open(f, 'r', encoding='utf-8'))) 
                for f in training_dir.glob('*.json'))
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"✅ Duplicates removed")
    print(f"✅ Missing labels fixed")
    print(f"\nFinal sentence count: {total}")
    print("="*80)

if __name__ == "__main__":
    main()
