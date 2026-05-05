"""
Change all "diarrhea" labels from SYMPTOM to DISEASE in training data
"""

import json
from pathlib import Path

def change_diarrhea_label(filepath):
    """Change diarrhea from SYMPTOM to DISEASE"""
    print(f"\n{'='*80}")
    print(f"Processing: {Path(filepath).name}")
    print(f"{'='*80}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Total examples: {len(data)}")
    
    changed_count = 0
    examples_changed = []
    
    for i, item in enumerate(data):
        text = item['text']
        entities = item['entities']
        
        modified = False
        new_entities = []
        
        for start, end, label in entities:
            entity_text = text[start:end].lower()
            
            # Check if this is "diarrhea" labeled as SYMPTOM
            if "diarrhea" in entity_text and label == "SYMPTOM":
                # Change to DISEASE
                new_entities.append([start, end, "DISEASE"])
                modified = True
                examples_changed.append({
                    "line": i + 1,
                    "text": text,
                    "entity": text[start:end],
                    "old_label": "SYMPTOM",
                    "new_label": "DISEASE"
                })
            else:
                new_entities.append([start, end, label])
        
        if modified:
            item['entities'] = new_entities
            changed_count += 1
    
    if changed_count > 0:
        print(f"\n✅ Changed {changed_count} examples")
        
        # Show some examples
        print(f"\nExamples of changes (showing first 5):")
        for ex in examples_changed[:5]:
            print(f"  Line {ex['line']}: '{ex['text']}'")
            print(f"    '{ex['entity']}': {ex['old_label']} → {ex['new_label']}")
        
        # Save
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Saved to: {filepath}")
    else:
        print(f"\n✅ No changes needed (diarrhea already labeled as DISEASE or not found)")
    
    return changed_count

def main():
    """Process all training files"""
    print("=" * 80)
    print("CHANGING DIARRHEA FROM SYMPTOM TO DISEASE")
    print("=" * 80)
    
    files = [
        "data/training/final_training_data.json",
        "data/training/natural_language_data.json",
        "data/training/complex_context_training.json",
        "data/training/correction_training.json",
        "data/training/final_corrections.json",
        "data/training/negative_examples.json",
    ]
    
    total_changed = 0
    
    for filepath in files:
        if Path(filepath).exists():
            changed = change_diarrhea_label(filepath)
            total_changed += changed
        else:
            print(f"\n⚠️  File not found: {filepath}")
    
    print("\n" + "=" * 80)
    print(f"✅ TOTAL CHANGED: {total_changed} examples across all files")
    print("=" * 80)
    
    if total_changed > 0:
        print("\n⚠️  IMPORTANT: You need to retrain the model for changes to take effect!")
        print("   Run: python train_model.py")

if __name__ == "__main__":
    main()
