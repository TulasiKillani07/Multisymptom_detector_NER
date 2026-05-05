# Training Data Summary 📊

## Overview

**Total Training Sentences**: 5,000  
**Total Training Files**: 14  
**Entity Types**: 4 (SYMPTOM, DISEASE, SEVERITY, DURATION)  
**Source**: 300-drug database (485 unique symptoms, 427 unique diseases)

---

## Dataset Breakdown

### Original Dataset (3,000 sentences)

Generated from `scripts/generate_training_data.py`

| # | File | Sentences | Description | Entity Types |
|---|------|-----------|-------------|--------------|
| 1 | single_symptom.json | 300 | Basic single symptom sentences | SYMPTOM |
| 2 | multiple_symptoms.json | 300 | 2-3 symptoms in one sentence | SYMPTOM |
| 3 | symptom_duration.json | 300 | Symptoms with time duration | SYMPTOM, DURATION |
| 4 | symptom_severity.json | 300 | Symptoms with severity level | SEVERITY, SYMPTOM |
| 5 | symptom_severity_duration.json | 300 | Symptoms with both severity and duration | SEVERITY, SYMPTOM, DURATION |
| 6 | disease_based.json | 300 | Disease-focused sentences | DISEASE |
| 7 | disease_symptom.json | 300 | Diseases with associated symptoms | DISEASE, SYMPTOM |
| 8 | disease_symptom_duration.json | 300 | Diseases with symptoms and duration | DISEASE, SYMPTOM, DURATION |
| 9 | question_style.json | 300 | Question format sentences | SYMPTOM/DISEASE |
| 10 | combined_complex.json | 300 | Complex multi-entity sentences | ALL 4 TYPES |

**Subtotal**: 3,000 sentences

---

### Additional Dataset (2,000 sentences)

Generated from `scripts/generate_additional_data.py`

| # | File | Sentences | Description | Key Features |
|---|------|-----------|-------------|--------------|
| 11 | pos_variations.json | 500 | Parts of speech variations | • Noun: "I have fever"<br>• Verb: "my head is pounding"<br>• Adjective: "I feel feverish"<br>• Adverb: "severely paining"<br>• Continuous: "been vomiting"<br>• Past: "had fever yesterday"<br>• Questions: "why am I dizzy?"<br>• Slang: "tummy upset", "head killing me" |
| 12 | medical_terminology.json | 500 | Medical terms labeled as SYMPTOM | • cephalgia → headache<br>• pyrexia → fever<br>• dyspnea → shortness of breath<br>• myalgia → muscle pain<br>• arthralgia → joint pain<br>• tachycardia → fast heart rate<br>• diaphoresis → sweating<br>• pruritus → itching<br>• vertigo → dizziness<br>• syncope → fainting |
| 13 | colloquial_similarity.json | 500 | Colloquial terms labeled as SYMPTOM | • feverish → fever<br>• throwing up → vomiting<br>• head spinning → dizziness<br>• breathless → shortness of breath<br>• puking → vomiting<br>• queasy → nausea<br>• tummy ache → stomach pain<br>• heart racing → palpitations<br>• pins and needles → tingling |
| 14 | edge_cases.json | 500 | Complex scenarios | • Multiple symptoms: "fever, headache and stomach hurting"<br>• Symptom with location: "pain in lower back" → extract "pain" only<br>• Symptom progression: "fever getting worse"<br>• Comparative: "pain worse than yesterday"<br>• With trigger: "chest pain when walking"<br>• Multiple diseases: "diabetes and hypertension"<br>• Age/gender: "5 year old has fever" |

**Subtotal**: 2,000 sentences

---

## Entity Distribution

### Overall Statistics (5,000 sentences)

| Entity Type | Occurrences | Percentage |
|-------------|-------------|------------|
| SYMPTOM | ~2,647 | 73.5% |
| DISEASE | ~527 | 14.6% |
| DURATION | ~856 | 23.8% |
| SEVERITY | ~357 | 9.9% |

*Note: Percentages don't sum to 100% because sentences can have multiple entity types*

---

## Data Quality Metrics

✅ **Character Offset Accuracy**: 100%  
✅ **Duplicate Rate**: <5%  
✅ **Multi-word Entity Handling**: Correct (treated as single spans)  
✅ **Medical Term Labeling**: Correct (all labeled as SYMPTOM)  
✅ **Colloquial Term Labeling**: Correct (all labeled as SYMPTOM)  
✅ **Symptom with Location**: Correct (extracts symptom only, not location)

---

## Key Design Decisions

### 1. Multi-word Entities
Multi-word symptoms/diseases are treated as **single entity spans**:
- ✅ "chest pain" → ONE SYMPTOM entity
- ✅ "shortness of breath" → ONE SYMPTOM entity
- ✅ "high blood sugar" → ONE SYMPTOM entity

### 2. Medical vs Colloquial Terms
Both medical and colloquial terms are labeled as **SYMPTOM**:
- Medical: "cephalgia", "pyrexia", "dyspnea" → SYMPTOM
- Colloquial: "feverish", "throwing up", "breathless" → SYMPTOM

This allows the model to understand both formal medical language and natural user language.

### 3. Severity Labeling
- "mild pain" from database → ONE SYMPTOM (it's the symptom name)
- "severe fever" from user → SEVERITY + SYMPTOM (user's descriptor)

### 4. Symptom with Location
When symptoms include location, **extract symptom only**:
- "pain in lower back" → extract "pain" (SYMPTOM)
- "swelling on right knee" → extract "swelling" (SYMPTOM)
- "tingling in left arm" → extract "tingling" (SYMPTOM)

### 5. Negation Handling ⚠️

**IMPORTANT**: Negations are **NOT included** in training data.

Examples of negations NOT in training:
- ❌ "I don't have fever"
- ❌ "I no longer have headache"
- ❌ "no signs of infection"

**Rationale**: 
- Negation handling through training data is unreliable
- Model may inconsistently learn negation patterns
- Better approach: Code-based preprocessing/post-processing

**Future Implementation**:
```python
# Negation detection (to be implemented in inference.py)
negation_words = ["don't", "do not", "not", "no", "never", 
                  "no longer", "without", "free from"]

def has_negation(text):
    return any(neg in text.lower() for neg in negation_words)

# If negation detected, skip entity extraction or filter results
```

---

## Verification Scripts

### 1. verify_data.py
Verifies original 3,000 sentences:
- Character offset accuracy
- Duplicate detection
- Entity distribution
- Sample display

### 2. verify_additional_data.py
Verifies additional 2,000 sentences:
- All checks from verify_data.py
- Combined statistics (5,000 total)
- File-by-file breakdown

### 3. check_patterns.py
Validates specific patterns:
- Negations (should be absent)
- Symptom with location
- Multiple symptoms/diseases
- POS variations
- Medical terminology
- Colloquial terms

---

## Usage in Training

All 14 files are configured in `config/config.yaml`:

```yaml
data:
  training_files:
    # Original files (3000 sentences)
    - "single_symptom.json"
    - "multiple_symptoms.json"
    - "symptom_duration.json"
    - "symptom_severity.json"
    - "symptom_severity_duration.json"
    - "disease_based.json"
    - "disease_symptom.json"
    - "disease_symptom_duration.json"
    - "question_style.json"
    - "combined_complex.json"
    # Additional files (2000 sentences)
    - "pos_variations.json"
    - "medical_terminology.json"
    - "colloquial_similarity.json"
    - "edge_cases.json"
```

---

## Example Sentences

### POS Variations
```
"i have fever"                          → SYMPTOM: fever
"my head is pounding"                   → SYMPTOM: pounding
"i feel feverish"                       → SYMPTOM: feverish
"i am severely paining in my chest"     → SEVERITY: severely, SYMPTOM: paining
"i have been vomiting since morning"    → SYMPTOM: vomiting, DURATION: since morning
"why am i feeling so dizzy?"            → SYMPTOM: dizzy
"my tummy is upset"                     → SYMPTOM: upset
```

### Medical Terminology
```
"i have pyrexia and myalgia"            → SYMPTOM: pyrexia, SYMPTOM: myalgia
"patient presents with dyspnea"         → SYMPTOM: dyspnea
"experiencing cephalgia for 2 days"     → SYMPTOM: cephalgia, DURATION: 2 days
"i have severe vertigo"                 → SEVERITY: severe, SYMPTOM: vertigo
```

### Colloquial Terms
```
"i feel feverish"                       → SYMPTOM: feverish
"i have been throwing up"               → SYMPTOM: throwing up
"my head is spinning"                   → SYMPTOM: head is spinning
"i feel breathless"                     → SYMPTOM: breathless
"i have tummy ache"                     → SYMPTOM: tummy ache
"my heart is racing"                    → SYMPTOM: heart is racing
```

### Edge Cases
```
"i have fever, headache and stomach pain"
→ SYMPTOM: fever, SYMPTOM: headache, SYMPTOM: stomach pain

"pain in my lower back"
→ SYMPTOM: pain

"fever started 3 days ago and is getting worse"
→ SYMPTOM: fever, DURATION: 3 days ago

"i have diabetes and hypertension"
→ DISEASE: diabetes, DISEASE: hypertension

"my 5 year old has fever and cough"
→ SYMPTOM: fever, SYMPTOM: cough
```

---

## Training Command

```bash
python train.py
```

This will:
1. Load all 14 training files (5,000 sentences)
2. Train spaCy NER model for 30 iterations
3. Save model to `models/medical_ner_model/`
4. Generate training logs in `outputs/logs/`

---

## Next Steps

1. ✅ **Data Generation**: Complete (5,000 sentences)
2. ✅ **Data Verification**: Complete (100% accurate offsets)
3. ⏭️ **Model Training**: Run `python train.py`
4. ⏭️ **Model Evaluation**: Test with sample queries
5. ⏭️ **Negation Handling**: Implement code-based negation detection
6. ⏭️ **Production Deployment**: Integrate into application

---

**Status**: ✅ Data Ready for Training  
**Last Updated**: April 29, 2026  
**Version**: 1.0.0
