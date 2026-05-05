# Training Data

## 📁 Current Training File

### `final_training_data.json`
- **Total sentences**: 3,711
- **Status**: ✅ Clean, verified, ready for training
- **Format**: JSON array with `text` and `entities` fields

#### Entity Counts
- **SYMPTOM**: 4,045
- **DISEASE**: 843
- **SEVERITY**: 851
- **DURATION**: 1,443

#### Pattern Coverage
1. ✅ Single symptom (600 sentences)
2. ✅ Multiple symptoms (500 sentences)
3. ✅ Symptom + Duration (500 sentences)
4. ✅ Severity + Symptom (500 sentences)
5. ✅ Severity + Symptom + Duration (400 sentences)
6. ✅ Disease-based (500 sentences)
7. ✅ Disease + Symptom (400 sentences)
8. ✅ Past tense (400 sentences)
9. ✅ Present continuous (300 sentences)
10. ✅ Combined tense (300 sentences)
11. ✅ Question style (300 sentences)
12. ✅ Colloquial/User language (300 sentences)

#### Quality Checks
- ✅ No overlapping entities
- ✅ All spans verified
- ✅ No duplicates
- ✅ Consistent entity classification
- ✅ User language support (colloquial terms)
- ✅ Normalized entities (using drug database)

#### Entity Combinations (Top 10)
1. `DURATION + SYMPTOM` (656 sentences)
2. `SYMPTOM` only (582 sentences)
3. `SYMPTOM + SYMPTOM` (483 sentences)
4. `SEVERITY + SYMPTOM` (454 sentences)
5. `DISEASE` only (445 sentences)
6. `DISEASE + SYMPTOM` (398 sentences)
7. `DURATION + SEVERITY + SYMPTOM` (397 sentences)
8. `DURATION + SYMPTOM + SYMPTOM` (202 sentences)
9. `DURATION + DURATION + SYMPTOM + SYMPTOM` (94 sentences)

#### Sample Examples

**Simple:**
```json
{
  "text": "i have headache",
  "entities": [[7, 15, "SYMPTOM"]]
}
```

**With Duration:**
```json
{
  "text": "i have headache since yesterday",
  "entities": [
    [7, 15, "SYMPTOM"],
    [16, 31, "DURATION"]
  ]
}
```

**With Severity:**
```json
{
  "text": "i have severe headache",
  "entities": [
    [7, 13, "SEVERITY"],
    [14, 22, "SYMPTOM"]
  ]
}
```

**Complex:**
```json
{
  "text": "i have severe headache since yesterday",
  "entities": [
    [7, 13, "SEVERITY"],
    [14, 22, "SYMPTOM"],
    [23, 38, "DURATION"]
  ]
}
```

**Disease + Symptom:**
```json
{
  "text": "i have diabetes with fatigue",
  "entities": [
    [7, 15, "DISEASE"],
    [21, 28, "SYMPTOM"]
  ]
}
```

---

## 📦 Archived Files

The `old_files_archive/` folder contains 23 old training files that had various issues:
- Missing DURATION labels
- Overlapping entities
- Inconsistent entity classification
- Wrong entity types
- Span misalignment

These files are kept for reference only and should **NOT** be used for training.

---

## 🎯 Usage

### For Training
The training script automatically loads `final_training_data.json`:

```python
python src/train_ner_model_v2.py
```

### For Verification
To verify the training data quality:

```python
python scripts/verify_training_data.py
```

---

## 📊 Data Source

This training data was generated from:
- **Drug database**: `data/raw/drug_data.json` (291 drugs)
- **Entity mappings**: `data/raw/entity_mappings_final.json`
- **Unique symptoms**: 51
- **Unique diseases**: 429

### Generation Script
```bash
python scripts/generate_final_training.py
```

---

## ✅ Quality Assurance

All data has been:
1. ✅ Programmatically generated (no manual errors)
2. ✅ Validated against drug database
3. ✅ Checked for overlapping entities
4. ✅ Verified for correct spans
5. ✅ Deduplicated
6. ✅ Normalized (consistent entity classification)
7. ✅ User language optimized (accepts colloquial terms)

---

## 🔄 Regeneration

If you need to regenerate the training data:

```bash
# 1. Ensure drug_data.json is up to date
# 2. Run generation script
python scripts/generate_final_training.py

# 3. Verify quality
python scripts/verify_training_data.py

# 4. Fix any issues (if needed)
python scripts/fix_final_training.py
```

---

**Last Updated**: 2026-04-30  
**Version**: 1.0 (Final)  
**Status**: ✅ Ready for Training
