"""
Merge all training data files into one final dataset
"""

import json
from pathlib import Path

print("=" * 80)
print("MERGING TRAINING DATA")
print("=" * 80)

all_data = []

# Load existing training data
file1 = Path("data/training/final_training_data.json")
if file1.exists():
    with open(file1, 'r', encoding='utf-8') as f:
        data1 = json.load(f)
    print(f"\n✅ Loaded {len(data1):,} from {file1.name}")
    all_data.extend(data1)

# Load natural language data
file2 = Path("data/training/natural_language_data.json")
if file2.exists():
    with open(file2, 'r', encoding='utf-8') as f:
        data2 = json.load(f)
    print(f"✅ Loaded {len(data2):,} from {file2.name}")
    all_data.extend(data2)

# Load new complex context data
file3 = Path("data/training/complex_context_training.json")
if file3.exists():
    with open(file3, 'r', encoding='utf-8') as f:
        data3 = json.load(f)
    print(f"✅ Loaded {len(data3):,} from {file3.name}")
    all_data.extend(data3)

print("\n" + "=" * 80)
print(f"📊 TOTAL EXAMPLES: {len(all_data):,}")
print("=" * 80)

# Count entity types
entity_counts = {"SYMPTOM": 0, "DISEASE": 0, "SEVERITY": 0, "DURATION": 0}
for item in all_data:
    for entity in item['entities']:
        label = entity[2]
        entity_counts[label] = entity_counts.get(label, 0) + 1

print("\n📈 Entity Distribution:")
for label, count in sorted(entity_counts.items()):
    print(f"   {label:10s}: {count:,}")

# Save merged data
output_file = Path("data/training/merged_training_data.json")
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(all_data, f, indent=2, ensure_ascii=False)

print(f"\n✅ Saved merged data to: {output_file}")
print(f"   Total examples: {len(all_data):,}")

print("\n" + "=" * 80)
print("✅ MERGE COMPLETE!")
print("=" * 80)
