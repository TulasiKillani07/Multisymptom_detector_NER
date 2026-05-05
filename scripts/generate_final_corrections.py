"""
Generate final correction examples for remaining issues
1. Filler words in entity spans (feeling, getting)
2. Incomplete duration spans
3. Merged severity + disease
"""

import json
from pathlib import Path

SYMPTOMS = [
    "fever", "headache", "cough", "nausea", "vomiting", "dizziness", 
    "fatigue", "weakness", "chest pain", "stomach pain", "back pain"
]

DISEASES = ["migraine", "diabetes", "hypertension", "asthma", "arthritis"]
SEVERITIES = ["mild", "moderate", "severe", "acute", "chronic"]

examples = []

# ============================================================================
# 1. FILLER WORDS - Should NOT be in entity span
# ============================================================================

print("Generating filler word corrections...")

# "feeling X" → label only X
for symptom in SYMPTOMS[:10]:
    text = f"feeling {symptom}"
    idx = text.find(symptom)
    examples.append({
        "text": text,
        "entities": [[idx, idx + len(symptom), "SYMPTOM"]]
    })

# "getting X" → label only X  
for symptom in SYMPTOMS[:10]:
    text = f"getting {symptom}"
    idx = text.find(symptom)
    examples.append({
        "text": text,
        "entities": [[idx, idx + len(symptom), "SYMPTOM"]]
    })

# "i am feeling X" → label only X
for symptom in SYMPTOMS[:10]:
    text = f"i am feeling {symptom}"
    idx = text.find(symptom)
    examples.append({
        "text": text,
        "entities": [[idx, idx + len(symptom), "SYMPTOM"]]
    })

print(f"   Generated {len(examples)} filler word examples")

# ============================================================================
# 2. COMPLETE DURATION SPANS
# ============================================================================

print("Generating complete duration examples...")

start_count = len(examples)

# "for the past X days" → label entire span
for num in [1, 2, 3, 5, 7]:
    for unit in ["days", "weeks", "months"]:
        for symptom in SYMPTOMS[:5]:
            text = f"{symptom} for the past {num} {unit}"
            
            # Find symptom
            idx_s = text.find(symptom)
            
            # Find duration
            dur = f"for the past {num} {unit}"
            idx_d = text.find(dur)
            
            examples.append({
                "text": text,
                "entities": [
                    [idx_s, idx_s + len(symptom), "SYMPTOM"],
                    [idx_d, idx_d + len(dur), "DURATION"]
                ]
            })

# "over the past X days" → label entire span
for num in [2, 3, 5]:
    for unit in ["days", "weeks"]:
        text = f"symptoms over the past {num} {unit}"
        dur = f"over the past {num} {unit}"
        idx_d = text.find(dur)
        
        examples.append({
            "text": text,
            "entities": [
                [idx_d, idx_d + len(dur), "DURATION"]
            ]
        })

print(f"   Generated {len(examples) - start_count} duration examples")

# ============================================================================
# 3. SEPARATE SEVERITY + DISEASE
# ============================================================================

print("Generating severity + disease separation examples...")

start_count = len(examples)

# "severe migraine" → TWO entities
for severity in SEVERITIES:
    for disease in DISEASES:
        text = f"{severity} {disease}"
        
        idx_sev = 0
        idx_dis = len(severity) + 1
        
        examples.append({
            "text": text,
            "entities": [
                [idx_sev, len(severity), "SEVERITY"],
                [idx_dis, idx_dis + len(disease), "DISEASE"]
            ]
        })

# "i have severe migraine" → TWO entities
for severity in SEVERITIES:
    for disease in DISEASES[:3]:
        text = f"i have {severity} {disease}"
        
        idx_sev = text.find(severity)
        idx_dis = text.find(disease)
        
        examples.append({
            "text": text,
            "entities": [
                [idx_sev, idx_sev + len(severity), "SEVERITY"],
                [idx_dis, idx_dis + len(disease), "DISEASE"]
            ]
        })

# "diagnosed with severe migraine" → TWO entities
for severity in SEVERITIES[:3]:
    for disease in DISEASES[:3]:
        text = f"diagnosed with {severity} {disease}"
        
        idx_sev = text.find(severity)
        idx_dis = text.find(disease)
        
        examples.append({
            "text": text,
            "entities": [
                [idx_sev, idx_sev + len(severity), "SEVERITY"],
                [idx_dis, idx_dis + len(disease), "DISEASE"]
            ]
        })

print(f"   Generated {len(examples) - start_count} severity+disease examples")

# ============================================================================
# VERIFY AND SAVE
# ============================================================================

print(f"\nTotal examples: {len(examples)}")

# Verify
errors = []
for i, item in enumerate(examples, 1):
    text = item['text']
    for start, end, label in item['entities']:
        extracted = text[start:end]
        if not extracted.strip() or extracted != extracted.strip():
            errors.append(f"Example {i}: Bad extraction '{extracted}'")

if errors:
    print(f"\n❌ Found {len(errors)} errors:")
    for error in errors[:10]:
        print(f"   {error}")
else:
    print("\n✅ All examples verified")
    
    # Save
    output_path = Path("data/training/final_corrections.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved to: {output_path}")
    print(f"   Total: {len(examples)} examples")
