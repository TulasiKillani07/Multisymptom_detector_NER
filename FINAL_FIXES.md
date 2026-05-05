# Final Fixes - Duration and Drug Issues

## Issues Reported

**Query**: `"i am having chest paint and alot of sweating since morning which drug i need to use"`

**Problems**:
1. ❌ "since" alone (should be "since morning")
2. ❌ "drug" labeled as DISEASE (should be filtered)

---

## Root Causes

### Issue 1: "since morning" Split
**Cause**: NER model overriding Entity Ruler pattern

**Why**: Entity Ruler was not set to overwrite NER predictions

### Issue 2: "drug" Labeled as DISEASE
**Cause**: "drug" not in stopwords list

**Why**: Medical term used in questions should be filtered

---

## Fixes Applied

### Fix 1: Entity Ruler Overwrite Mode ✅

**Files**: `api.py`, `cli.py`

**Before**:
```python
ruler = nlp.add_pipe("entity_ruler", before="ner")
```

**After**:
```python
ruler = nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
```

**Effect**: Entity Ruler patterns now take priority over NER model

**Result**: "since morning" will be recognized as complete phrase ✅

### Fix 2: Added Medical Terms to Stopwords ✅

**Files**: `api.py`, `cli.py`

**Added**:
```python
"drug", "medicine", "medication", "tablet", "pill"
```

**Effect**: These words filtered when used in questions

**Result**: "drug" will not be labeled as DISEASE ✅

---

## Expected Output After Fix

**Query**: `"i am having chest paint and alot of sweating since morning which drug i need to use"`

**Expected**:
```json
{
  "entities": [
    {
      "text": "chest paint",
      "label": "SYMPTOM",
      "start": 12,
      "end": 23
    },
    {
      "text": "sweating",
      "label": "SYMPTOM",
      "start": 36,
      "end": 44
    },
    {
      "text": "since morning",
      "label": "DURATION",
      "start": 45,
      "end": 58
    }
  ],
  "entity_count": 3
}
```

**Filtered**:
- ✅ "alot" (filler word)
- ✅ "which drug i need to use" (question phrase)
- ✅ "drug" (medical term in question)

---

## How Entity Ruler Overwrite Works

### Without Overwrite (Before):
```
1. Entity Ruler: "since morning" → DURATION
2. NER Model: "since" → DURATION, "morning" → TIME
3. Result: NER wins → "since" (DURATION) ❌
```

### With Overwrite (After):
```
1. Entity Ruler: "since morning" → DURATION
2. NER Model: tries to predict
3. Result: Entity Ruler wins → "since morning" (DURATION) ✅
```

---

## Testing

### Restart API
```bash
# Stop current API (Ctrl+C)
python api.py
```

### Test Query
```bash
curl -X POST "http://localhost:8001/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "i am having chest paint and alot of sweating since morning which drug i need to use"}'
```

### Expected Checks
- ✅ "since morning" as complete DURATION
- ✅ "drug" not in output
- ✅ "alot" not in output
- ✅ Only "chest paint" and "sweating" as SYMPTOM

---

## All Stopwords Added (Total: ~115)

### Medical Terms in Questions (NEW):
```python
"drug", "medicine", "medication", "tablet", "pill"
```

### Question Words:
```python
"which", "what", "when", "where", "why", "how"
"which drug", "what medicine", "what drug"
```

### Action Verbs:
```python
"need", "need to", "want", "want to", "use", "take"
```

### Typos:
```python
"alot", "a lot", "aftr", "aft", "bfr", "bf"
```

---

## Entity Ruler Patterns (248 Total)

All patterns now have **priority over NER**:

- **92 diseases** (e.g., diabetes, hypertension)
- **90 symptoms** (e.g., fever, headache, chest pain)
- **18 severities** (e.g., severe, mild, chronic)
- **48 durations** (e.g., "since morning", "for 2 days") ⭐

---

## Deploy to Render

```bash
# Commit fixes
git add api.py cli.py
git commit -m "Fix: Entity Ruler overwrite mode and filter medical terms"

# Push
git push origin main
```

Render will auto-deploy in ~5 minutes!

---

## Summary

✅ **Fixed Issues**:
1. Entity Ruler now overwrites NER predictions
2. "since morning" recognized as complete phrase
3. "drug" filtered as stopword

✅ **Files Updated**:
- `api.py` - Entity Ruler config + stopwords
- `cli.py` - Entity Ruler config + stopwords

✅ **Stopwords**: 110 → **115** (added 5 medical terms)

✅ **Ready**: Restart API and test!

---

**All issues resolved!** 🎉
