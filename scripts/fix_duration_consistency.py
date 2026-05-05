"""
Fix duration labeling consistency across all files
Rule: Label ONLY the time value (1 day, 2 weeks), NOT the preposition (since, for)
"""

import json
import re
from pathlib import Path

def extract_time_value(text, start, end):
    """
    Extract just the time value from a duration span
    Examples:
    - "since 1 day" → "1 day"
    - "for 2 weeks" → "2 weeks"
    - "since yesterday" → "yesterday"
    """
    duration_text = text[start:end]
    
    # Remove leading prepositions
    prepositions = ["since", "for", "from", "about", "around"]
    for prep in prepositions:
        if duration_text.startswith(prep + " "):
            # Find the time value after preposition
            time_value = duration_text[len(prep):].strip()
            # Find position in original text
            new_start = text.find(time_value, start)
            if new_start != -1:
                return new_start, new_start + len(time_value)
    
    return start, end

def fix_file(filepath):
    """Fix duration labeling in a file"""
    print(f"\n{'='*80}")
    print(f"Fixing: {Path(filepath).name}")
    print(f"{'='*80}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Total examples: {len(data)}")
    
    fixed_count = 0
    examples_fixed = []
    
    for i, item in enumerate(data):
        text = item['text']
        entities = item['entities']
        
        modified = False
        new_entities = []
        
        for start, end, label in entities:
            if label == "DURATION":
                extracted = text[start:end]
                
                # Check if it includes preposition
                if extracted.startswith(("since ", "for ", "from ", "about ", "around ")):
                    # Fix it
                    new_start, new_end = extract_time_value(text, start, end)
                    new_entities.append([new_start, new_end, label])
                    modified = True
                    examples_fixed.append({
                        "line": i + 1,
                        "text": text,
                        "old": extracted,
                        "new": text[new_start:new_end]
                    })
                else:
                    new_entities.append([start, end, label])
            else:
                new_entities.append([start, end, label])
        
        if modified:
            item['entities'] = new_entities
            fixed_count += 1
    
    print(f"✅ Fixed {fixed_count} examples")
    
    # Show some examples
    if examples_fixed:
        print(f"\nExamples of fixes (showing first 5):")
        for ex in examples_fixed[:5]:
            print(f"  Line {ex['line']}: '{ex['text']}'")
            print(f"    Old: '{ex['old']}' → New: '{ex['new']}'")
    
    # Save
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved to: {filepath}")
    
    return fixed_count

def main():
    """Fix all files"""
    print("=" * 80)
    print("FIXING DURATION CONSISTENCY")
    print("=" * 80)
    print("\nRule: Label ONLY time value (1 day, 2 weeks)")
    print("      NOT prepositions (since, for, from)")
    
    files = [
        "data/training/final_training_data.json",
        "data/training/natural_language_data.json",
        "data/training/complex_context_training.json"
    ]
    
    total_fixed = 0
    
    for filepath in files:
        if Path(filepath).exists():
            fixed = fix_file(filepath)
            total_fixed += fixed
        else:
            print(f"\n⚠️  File not found: {filepath}")
    
    print("\n" + "=" * 80)
    print(f"✅ TOTAL FIXED: {total_fixed} examples across all files")
    print("=" * 80)

if __name__ == "__main__":
    main()
