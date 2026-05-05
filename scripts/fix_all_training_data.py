"""Fix all training data files for consistency"""
import json
import re
from pathlib import Path

SEVERITY_WORDS = ["mild", "moderate", "severe", "acute", "chronic", "slight", "extreme", "intense", "very severe"]

def find_word_boundaries(text, word):
    """Find word with proper boundaries"""
    escaped = re.escape(word)
    pattern = r'\b' + escaped + r'\b'
    matches = []
    for match in re.finditer(pattern, text):
        matches.append((match.start(), match.end()))
    return matches

def fix_file(filepath):
    """Fix a single training file"""
    print(f"\n{'='*80}")
    print(f"Fixing: {Path(filepath).name}")
    print(f"{'='*80}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Total examples: {len(data)}")
    
    fixed_count = 0
    
    for i, item in enumerate(data):
        text = item['text']
        entities = item['entities']
        original_count = len(entities)
        
        # Convert to list of dicts for easier manipulation
        entity_list = [{"start": e[0], "end": e[1], "label": e[2]} for e in entities]
        
        # Check for "very severe" - should be one entity
        if "very severe" in text:
            # Remove any separate "very" or "severe" labels
            entity_list = [e for e in entity_list if text[e["start"]:e["end"]] not in ["very", "severe"]]
            
            # Add "very severe" as one entity
            positions = find_word_boundaries(text, "very severe")
            for start, end in positions:
                # Check if already exists
                exists = any(e["start"] == start and e["end"] == end for e in entity_list)
                if not exists:
                    entity_list.append({"start": start, "end": end, "label": "SEVERITY"})
        
        # Check for missing severity labels
        for sev_word in SEVERITY_WORDS:
            if sev_word == "very severe":
                continue  # Already handled
            
            positions = find_word_boundaries(text, sev_word)
            labeled_positions = [(e["start"], e["end"]) for e in entity_list 
                                if text[e["start"]:e["end"]] == sev_word and e["label"] == "SEVERITY"]
            
            # Add missing severity labels
            for start, end in positions:
                if (start, end) not in labeled_positions:
                    # Check if this is part of a disease name
                    # Common patterns: "acute migraine", "chronic bronchitis", etc.
                    is_disease_modifier = False
                    
                    # Check if followed by a disease entity
                    for e in entity_list:
                        if e["label"] == "DISEASE" and e["start"] > end and e["start"] - end <= 2:
                            # This severity modifies a disease, still label it
                            pass
                    
                    # Add the severity
                    entity_list.append({"start": start, "end": end, "label": "SEVERITY"})
        
        # Remove duplicates
        seen = set()
        unique_entities = []
        for e in entity_list:
            key = (e["start"], e["end"], e["label"])
            if key not in seen:
                seen.add(key)
                unique_entities.append(e)
        
        # Sort by start position
        unique_entities.sort(key=lambda x: x["start"])
        
        # Check for overlaps and remove
        final_entities = []
        for e in unique_entities:
            overlaps = False
            for f in final_entities:
                if not (e["end"] <= f["start"] or e["start"] >= f["end"]):
                    # Overlap detected - keep the longer one
                    if (e["end"] - e["start"]) > (f["end"] - f["start"]):
                        final_entities.remove(f)
                    else:
                        overlaps = True
                    break
            
            if not overlaps:
                final_entities.append(e)
        
        # Convert back to list format
        item['entities'] = [[e["start"], e["end"], e["label"]] for e in final_entities]
        
        if len(item['entities']) != original_count:
            fixed_count += 1
    
    print(f"✅ Fixed {fixed_count} examples")
    
    # Save
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved to: {filepath}")
    
    return fixed_count

def main():
    """Fix all files"""
    print("=" * 80)
    print("FIXING ALL TRAINING DATA FILES")
    print("=" * 80)
    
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
