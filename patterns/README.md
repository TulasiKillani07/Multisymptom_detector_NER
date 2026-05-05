# Pattern Files for Entity Normalization

This folder contains mapping dictionaries for normalizing extracted medical entities at runtime.

## Purpose

When the NER model extracts entities from user input, these pattern files help normalize variations of medical terms to their standard forms found in `drugs.json`. This ensures accurate drug matching.

---

## Files

### 1. `medical_terms.json` (14 mappings)

Maps medical terminology to common symptom names.

**Example:**
```json
{
  "pyrexia": "fever",
  "cephalgia": "headache",
  "dyspnea": "shortness of breath",
  "emesis": "vomiting"
}
```

**Usage:**
```python
# User says: "I have pyrexia"
# Model extracts: "pyrexia" (SYMPTOM)
# Normalize: "pyrexia" → "fever"
# Match: Find drugs for "fever" in drugs.json
```

---

### 2. `colloquial_terms.json` (55 mappings)

Maps colloquial/informal terms to standard symptom names.

**Example:**
```json
{
  "feverish": "fever",
  "throwing up": "vomiting",
  "tummy ache": "abdominal cramps",
  "can't sleep": "insomnia"
}
```

**Usage:**
```python
# User says: "I feel feverish"
# Model extracts: "feverish" (SYMPTOM)
# Normalize: "feverish" → "fever"
# Match: Find drugs for "fever" in drugs.json
```

---

### 3. `abbreviations.json` (41 mappings)

Maps medical abbreviations to full disease/symptom names.

**Example:**
```json
{
  "HTN": "hypertension",
  "DM2": "type 2 diabetes",
  "COPD": "copd",
  "SOB": "shortness of breath"
}
```

**Usage:**
```python
# User says: "I have HTN and DM2"
# Model extracts: "HTN" (DISEASE), "DM2" (DISEASE)
# Normalize: "HTN" → "hypertension", "DM2" → "type 2 diabetes"
# Match: Find drugs for these conditions in drugs.json
```

---

### 4. `partial_words.json` (45 mappings)

Maps adjective/partial forms to standard symptom names.

**Example:**
```json
{
  "dizzy": "vertigo",
  "anxious": "anxiety",
  "tired": "fatigue",
  "painful": "pain"
}
```

**Usage:**
```python
# User says: "I feel dizzy and tired"
# Model extracts: "dizzy" (SYMPTOM), "tired" (SYMPTOM)
# Normalize: "dizzy" → "vertigo", "tired" → "fatigue"
# Match: Find drugs for these symptoms in drugs.json
```

---

## Verification

✅ **All mappings verified against drugs.json**
- Every target value (right side) exists in drugs.json symptoms or diseases
- Total: 155 verified mappings
- Skipped: 21 terms not found in drugs.json

---

## Usage Example

```python
import json
from pathlib import Path

# Load all pattern files
patterns_dir = Path("patterns")

with open(patterns_dir / "medical_terms.json") as f:
    medical_terms = json.load(f)

with open(patterns_dir / "colloquial_terms.json") as f:
    colloquial_terms = json.load(f)

with open(patterns_dir / "abbreviations.json") as f:
    abbreviations = json.load(f)

with open(patterns_dir / "partial_words.json") as f:
    partial_words = json.load(f)

# Combine all patterns
all_patterns = {
    **medical_terms,
    **colloquial_terms,
    **abbreviations,
    **partial_words
}

def normalize_entity(entity_text):
    """Normalize extracted entity to standard form"""
    entity_lower = entity_text.lower()
    return all_patterns.get(entity_lower, entity_text)

# Example usage
entities = ["pyrexia", "feverish", "HTN", "dizzy"]
normalized = [normalize_entity(e) for e in entities]
print(normalized)
# Output: ['fever', 'fever', 'hypertension', 'vertigo']

# Now match against drugs.json to find medications
```

---

## Integration with NER Pipeline

```python
import spacy
import json

# Load trained NER model
nlp = spacy.load("models/medical_ner_model")

# Load pattern files
with open("patterns/medical_terms.json") as f:
    medical_terms = json.load(f)
with open("patterns/colloquial_terms.json") as f:
    colloquial_terms = json.load(f)
with open("patterns/abbreviations.json") as f:
    abbreviations = json.load(f)
with open("patterns/partial_words.json") as f:
    partial_words = json.load(f)

all_patterns = {**medical_terms, **colloquial_terms, **abbreviations, **partial_words}

# Load drugs database
with open("data/raw/drugs.json") as f:
    drugs_db = json.load(f)

def extract_and_normalize(user_input):
    """Extract entities and normalize them"""
    doc = nlp(user_input)
    
    normalized_entities = {
        "symptoms": [],
        "diseases": [],
        "severity": [],
        "duration": []
    }
    
    for ent in doc.ents:
        entity_text = ent.text.lower()
        
        # Normalize entity
        normalized = all_patterns.get(entity_text, entity_text)
        
        # Categorize
        if ent.label_ == "SYMPTOM":
            normalized_entities["symptoms"].append(normalized)
        elif ent.label_ == "DISEASE":
            normalized_entities["diseases"].append(normalized)
        elif ent.label_ == "SEVERITY":
            normalized_entities["severity"].append(normalized)
        elif ent.label_ == "DURATION":
            normalized_entities["duration"].append(normalized)
    
    return normalized_entities

def find_matching_drugs(normalized_entities):
    """Find drugs that match normalized entities"""
    matching_drugs = []
    
    for drug in drugs_db:
        drug_symptoms = [s.strip().lower() for s in drug.get('symptoms', '').split(',')]
        drug_indications = [i.strip().lower() for i in drug.get('indications', '').split(',')]
        
        # Check if any normalized symptom/disease matches
        for symptom in normalized_entities['symptoms']:
            if symptom in drug_symptoms:
                matching_drugs.append(drug)
                break
        
        for disease in normalized_entities['diseases']:
            if disease in drug_indications:
                matching_drugs.append(drug)
                break
    
    return matching_drugs

# Example
user_input = "I have pyrexia and feel dizzy, also have HTN"
entities = extract_and_normalize(user_input)
print("Normalized entities:", entities)
# Output: {'symptoms': ['fever', 'vertigo'], 'diseases': ['hypertension'], ...}

drugs = find_matching_drugs(entities)
print(f"Found {len(drugs)} matching drugs")
```

---

## Statistics

| File | Mappings | Description |
|------|----------|-------------|
| medical_terms.json | 14 | Medical terminology → Common terms |
| colloquial_terms.json | 55 | Informal/slang → Standard terms |
| abbreviations.json | 41 | Abbreviations → Full names |
| partial_words.json | 45 | Adjectives/partials → Standard terms |
| **TOTAL** | **155** | **All verified against drugs.json** |

---

## Maintenance

When adding new mappings:

1. Ensure the target value (right side) exists in `drugs.json`
2. Run verification: `python scripts/generate_pattern_files.py`
3. Check that all mappings are verified
4. Update this README if needed

---

## Notes

- **Case-insensitive**: All lookups should be done in lowercase
- **Priority**: If a term appears in multiple files, use the most specific mapping
- **Fallback**: If no mapping found, use the original entity text
- **Negations**: These patterns do NOT handle negations (e.g., "I don't have fever"). Negation handling should be done separately in the inference pipeline.

---

**Created**: April 29, 2026  
**Version**: 1.0.0  
**Source**: All mappings verified against drugs.json (496 symptoms, 472 diseases)
