"""
Fix ALL training files to use FULL duration spans
New rule: Label the ENTIRE duration phrase including prepositions
Examples:
- "since morning" → label "since morning" (not just "morning")
- "for 3 days" → label "for 3 days" (not just "3 days")
- "yesterday evening" → label "yesterday evening" (not split)
"""

import json
import re
from pathlib import Path

def expand_duration_span(text, start, end):
    """
    Expand duration span to include prepositions and complete phrases
    """
    duration_text = text[start:end]
    
    # Check for prepositions before
    prepositions = ["since", "for", "from", "about", "around", "over"]
    
    # Look backwards for preposition
    search_start = max(0, start - 10)
    before_text = text[search_start:start].strip()
    
    for prep in prepositions:
        if before_text.endswith(prep):
            # Include the preposition
            new_start = start - len(prep) - 1
            # Make sure we don't go negative
            if new_start >= 0 and text[new_start:new_start + len(prep)] == prep:
                start = new_start
                break
    
    # Check for compound time phrases (yesterday evening, last night, etc.)
    time_compounds = [
        ("yesterday", "evening"),
        ("yesterday", "morning"),
        ("yesterday", "afternoon"),
        ("last", "night"),
        ("last", "week"),
        ("last", "month"),
        ("this", "morning"),
        ("this", "evening"),
        ("this", "afternoon"),
    ]
    
    # Check if we need to expand forward
    after_start = end
    after_end = min(len(text), end + 10)
    after_text = text[after_start:after_end].strip()
    
    for first, second in time_compounds:
        if first in duration_text and after_text.startswith(second):
            # Expand to include second part
            end = after_start + len(second)
            break
    
    # Check if we need to expand backward
    before_end = start
    before_start = max(0, start - 10)
    before_text = text[before_start:before_end].strip()
    
    for first, second in time_compounds:
        if second in duration_text and before_text.endswith(first):
            # Expand to include first part
            start = before_end - len(first)
            break
    
    return start, end

def fix_file(filepath):
    """Fix duration spans in a file"""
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
                # Expand the span
                new_start, new_end = expand_duration_span(text, start, end)
                
                if new_start != start or new_end != end:
                    modified = True
                    examples_fixed.append({
                        "line": i + 1,
                        "text": text,
                        "old": text[start:end],
                        "new": text[new_start:new_end]
                    })
                
                new_entities.append([new_start, new_end, label])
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
    print("FIXING ALL DURATIONS TO FULL SPANS")
    print("=" * 80)
    print("\nNew rule: Label ENTIRE duration phrase")
    print("  - 'since morning' → label 'since morning'")
    print("  - 'for 3 days' → label 'for 3 days'")
    print("  - 'yesterday evening' → label 'yesterday evening'")
    
    files = [
        "data/training/final_training_data.json",
        "data/training/natural_language_data.json",
        "data/training/complex_context_training.json",
        "data/training/correction_training.json",
        "data/training/final_corrections.json",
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
