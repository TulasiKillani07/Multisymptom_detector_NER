"""Remove duplicate training examples from all files"""
import json
from pathlib import Path

files = [
    "data/training/final_training_data.json",
    "data/training/natural_language_data.json",
    "data/training/complex_context_training.json",
    "data/training/correction_training.json",
    "data/training/final_corrections.json",
    "data/training/negative_examples.json",
]

print("=" * 80)
print("REMOVING DUPLICATE TRAINING EXAMPLES")
print("=" * 80)

# Track seen texts globally (across all files)
seen_texts = set()
total_removed = 0
total_before = 0
total_after = 0

for filepath in files:
    p = Path(filepath)
    if not p.exists():
        print(f"\n⚠️  File not found: {filepath}")
        continue
    
    print(f"\n{'='*80}")
    print(f"Processing: {p.name}")
    print(f"{'='*80}")
    
    # Load data
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    before_count = len(data)
    total_before += before_count
    
    # Remove duplicates
    unique_data = []
    removed_count = 0
    
    for item in data:
        text = item['text']
        
        if text not in seen_texts:
            # First time seeing this text - keep it
            seen_texts.add(text)
            unique_data.append(item)
        else:
            # Duplicate - skip it
            removed_count += 1
    
    after_count = len(unique_data)
    total_after += after_count
    total_removed += removed_count
    
    print(f"Before: {before_count} examples")
    print(f"After:  {after_count} examples")
    print(f"Removed: {removed_count} duplicates")
    
    # Save cleaned data
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(unique_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved to: {filepath}")

# Summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total examples before: {total_before}")
print(f"Total examples after:  {total_after}")
print(f"Total removed:         {total_removed}")
print(f"Reduction:             {(total_removed/total_before)*100:.1f}%")
print("=" * 80)
print("\n✅ All duplicates removed!")
print("\n⚠️  IMPORTANT: You should retrain the model for changes to take effect!")
print("   Run: python train_model.py")
