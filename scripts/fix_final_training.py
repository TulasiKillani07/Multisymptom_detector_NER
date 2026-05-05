"""
Fix issues in final training data
"""

import json

# Load data
with open('data/training/final_training_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("="*80)
print("🔧 FIXING TRAINING DATA ISSUES")
print("="*80)

fixed_count = 0
removed_count = 0

# Fix overlapping entities
for i, item in enumerate(data):
    text = item['text']
    entities = item['entities']
    
    # Check for overlaps
    has_overlap = False
    for j, e1 in enumerate(entities):
        for k, e2 in enumerate(entities):
            if j < k:
                s1, e1_end, _ = e1
                s2, e2_end, _ = e2
                # Check overlap
                if not (e1_end <= s2 or e2_end <= s1):
                    has_overlap = True
                    print(f"\n❌ Line {i}: Overlapping entities")
                    print(f"   Text: \"{text}\"")
                    print(f"   Entity 1: [{s1}:{e1_end}] \"{text[s1:e1_end]}\" ({e1[2]})")
                    print(f"   Entity 2: [{s2}:{e2_end}] \"{text[s2:e2_end]}\" ({e2[2]})")
                    
                    # Remove the shorter entity
                    if (e1_end - s1) < (e2_end - s2):
                        print(f"   → Removing entity 1")
                        entities.remove(e1)
                    else:
                        print(f"   → Removing entity 2")
                        entities.remove(e2)
                    
                    fixed_count += 1
                    break
        if has_overlap:
            break

# Save fixed data
with open('data/training/final_training_data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"\n" + "="*80)
print("✅ FIXES APPLIED")
print("="*80)
print(f"\nFixed overlaps: {fixed_count}")
print(f"Total sentences: {len(data)}")

print("\n🎯 Training data is now ready!")
