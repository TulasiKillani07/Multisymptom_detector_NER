"""
Fix grammatical issues in training data
"""

import json

# Load data
with open('data/training/final_training_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("="*80)
print("🔧 FIXING GRAMMATICAL ISSUES")
print("="*80)

fixed_count = 0
removed_count = 0
issues_found = []

# Check for grammatical errors
for i, item in enumerate(data):
    text = item['text']
    
    # Check for double verbs
    if 'feeling feel' in text:
        issues_found.append((i, text, "Double verb: 'feeling feel'"))
    elif 'having have' in text:
        issues_found.append((i, text, "Double verb: 'having have'"))
    elif 'experiencing experience' in text:
        issues_found.append((i, text, "Double verb: 'experiencing experience'"))
    
    # Check for other common errors
    if text.startswith('my ') and ' is ' in text and text.count(' is ') > 1:
        issues_found.append((i, text, "Multiple 'is' in sentence"))

print(f"\n📊 Found {len(issues_found)} grammatical issues:")
for idx, text, issue in issues_found[:20]:
    print(f"   Line {idx}: {issue}")
    print(f"      \"{text}\"")

# Remove problematic entries
if issues_found:
    print(f"\n🔄 Removing {len(issues_found)} problematic sentences...")
    indices_to_remove = set(idx for idx, _, _ in issues_found)
    data = [item for i, item in enumerate(data) if i not in indices_to_remove]
    removed_count = len(issues_found)

# Save fixed data
with open('data/training/final_training_data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"\n✅ Fixed! Removed {removed_count} sentences")
print(f"📊 New total: {len(data)} sentences")

# Verify entity counts
from collections import defaultdict
entity_counts = defaultdict(int)
for item in data:
    for entity in item['entities']:
        entity_counts[entity[2]] += 1

print(f"\n📊 Entity counts after fix:")
for entity_type in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
    count = entity_counts[entity_type]
    print(f"   {entity_type:10}: {count:5}")

print("\n" + "="*80)
print("✅ GRAMMAR FIX COMPLETE!")
print("="*80)
