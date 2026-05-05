# CLI Usage Guide

## Overview

Use the Medical NER model directly from the terminal without starting the API server.

**File**: `cli.py`

## Features

✅ Same logic as API:
- Entity Ruler (248 patterns)
- Negation detection
- Stopword filtering
- Stopword trimming from entity boundaries

✅ Three modes:
1. **Single query mode** - Pass query as argument
2. **Interactive mode** - Type queries interatively
3. **Batch mode** - Process multiple queries (via script)

---

## Installation

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies (if not already)
pip install -r requirements.txt
```

---

## Usage

### 1. Single Query Mode

Pass your query as a command-line argument:

```bash
python cli.py "I have fever and headache"
```

**Output:**
```
======================================================================
Query: I have fever and headache
======================================================================

Found 2 entities:

  SYMPTOM:
    • fever
    • headache
======================================================================
```

### 2. Interactive Mode

Run without arguments to enter interactive mode:

```bash
python cli.py
```

**Example session:**
```
======================================================================
MEDICAL NER - INTERACTIVE MODE
======================================================================
Enter your symptoms/queries (or 'quit' to exit)
======================================================================

Your query: I have severe chest pain since morning
======================================================================
Query: I have severe chest pain since morning
======================================================================

Found 3 entities:

  SYMPTOM:
    • chest pain
  SEVERITY:
    • severe
  DURATION:
    • since morning
======================================================================

Your query: no fever but cough
======================================================================
Query: no fever but cough
======================================================================

Found 1 entities:

  SYMPTOM:
    • cough
======================================================================

Your query: quit
👋 Goodbye!
```

### 3. Batch Mode (via Python script)

Create a script to process multiple queries:

```python
from cli import load_ner_model, predict_single, print_result

# Load model once
nlp = load_ner_model()

# Process multiple queries
queries = [
    "I have fever and headache",
    "severe chest pain since yesterday",
    "no cough but wheezing"
]

for query in queries:
    result = predict_single(nlp, query)
    print_result(result)
```

---

## Examples

### Example 1: Simple Symptoms
```bash
python cli.py "fever and headache"
```
**Output:**
```
SYMPTOM:
  • fever
  • headache
```

### Example 2: With Severity and Duration
```bash
python cli.py "severe headache for 3 days"
```
**Output:**
```
SYMPTOM:
  • headache
SEVERITY:
  • severe
DURATION:
  • for 3 days
```

### Example 3: With Negation
```bash
python cli.py "no fever but cough"
```
**Output:**
```
SYMPTOM:
  • cough
```
(Note: "fever" is negated and removed)

### Example 4: With Disease
```bash
python cli.py "I have diabetes and high blood pressure"
```
**Output:**
```
DISEASE:
  • diabetes
  • high blood pressure
```

### Example 5: Complex Query
```bash
python cli.py "severe chest pain and sweating, maybe heart attack"
```
**Output:**
```
SYMPTOM:
  • chest pain
  • sweating
SEVERITY:
  • severe
DISEASE:
  • heart attack
```
(Note: "maybe" is trimmed from "heart attack")

### Example 6: With Stopword Filtering
```bash
python cli.py "feverish feeling but temperature is normal"
```
**Output:**
```
SYMPTOM:
  • feverish
```
(Note: "feeling", "temperature", "normal" are filtered)

---

## Comparison: CLI vs API

| Feature | CLI (`cli.py`) | API (`api.py`) |
|---------|----------------|----------------|
| **Entity Ruler** | ✅ 248 patterns | ✅ 248 patterns |
| **Negation Detection** | ✅ Manual method | ✅ Manual + negspacy |
| **Stopword Filtering** | ✅ 100+ stopwords | ✅ 100+ stopwords |
| **Stopword Trimming** | ✅ Yes | ✅ Yes |
| **Interactive Mode** | ✅ Yes | ❌ No |
| **Web Interface** | ❌ No | ✅ Yes (Swagger) |
| **Batch Processing** | ✅ Via script | ✅ /batch-predict |
| **Network Required** | ❌ No | ✅ Yes |
| **Use Case** | Testing, debugging | Production, integration |

---

## Advanced Usage

### Get JSON Output

Modify `cli.py` to output JSON:

```python
import json

result = predict_single(nlp, "fever and headache")
print(json.dumps(result, indent=2))
```

**Output:**
```json
{
  "text": "fever and headache",
  "entities": [
    {
      "text": "fever",
      "label": "SYMPTOM",
      "start": 0,
      "end": 5
    },
    {
      "text": "headache",
      "label": "SYMPTOM",
      "start": 10,
      "end": 18
    }
  ],
  "entity_count": 2
}
```

### Process File Input

```bash
# Create input file
echo "fever and headache" > queries.txt
echo "severe chest pain" >> queries.txt

# Process each line
while read query; do
    python cli.py "$query"
done < queries.txt
```

### Pipe Input

```bash
echo "fever and headache" | xargs python cli.py
```

---

## Troubleshooting

### Model Not Found
```
❌ Error loading model: [E050] Can't find model 'models/medical_ner_model'
```

**Solution:**
```bash
# Train the model first
python train_model.py
```

### Pattern File Not Found
```
⚠️  Pattern file not found: patterns/entity_ruler_patterns.json
```

**Solution:**
- Ensure `patterns/entity_ruler_patterns.json` exists
- Check file path is correct

### No Entities Found
```
No entities found.
```

**Possible reasons:**
1. All entities were negated
2. All entities were filtered as stopwords
3. Model didn't recognize the terms

**Debug:**
```python
# Check what the model sees before filtering
doc = nlp("your query")
for ent in doc.ents:
    print(f"{ent.text} ({ent.label_})")
```

---

## Performance

### Speed
- **First query**: ~2-3 seconds (model loading)
- **Subsequent queries**: ~50-100ms per query

### Memory
- **Model size**: ~400MB
- **RAM usage**: ~500MB

---

## Tips

1. **Use quotes** for multi-word queries:
   ```bash
   python cli.py "fever and headache"  # ✅ Good
   python cli.py fever and headache    # ❌ Bad (only processes "fever")
   ```

2. **Interactive mode** is best for testing:
   ```bash
   python cli.py  # No arguments
   ```

3. **Batch processing** is faster for multiple queries:
   - Load model once
   - Process many queries

4. **Check entity positions** for debugging:
   ```python
   result = predict_single(nlp, "fever")
   print(result['entities'][0]['start'])  # 0
   print(result['entities'][0]['end'])    # 5
   ```

---

## Quick Reference

```bash
# Single query
python cli.py "your query here"

# Interactive mode
python cli.py

# Exit interactive mode
quit
# or
exit
# or
Ctrl+C
```

---

**Ready to use!** 🚀
