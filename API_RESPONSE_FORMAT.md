# API Response Format

## Clean Response Structure

Since negated entities are automatically removed from the output, we don't need to include negation fields in the response.

### Entity Model

```json
{
  "text": "headache",
  "label": "SYMPTOM",
  "start": 0,
  "end": 8
}
```

**Fields:**
- `text`: The entity text
- `label`: Entity type (SYMPTOM, DISEASE, SEVERITY, DURATION)
- `start`: Character start position
- `end`: Character end position

### Single Prediction Response

**Endpoint**: `POST /predict`

**Request:**
```json
{
  "text": "i have severe headache since morning"
}
```

**Response:**
```json
{
  "text": "i have severe headache since morning",
  "entities": [
    {
      "text": "severe",
      "label": "SEVERITY",
      "start": 7,
      "end": 13
    },
    {
      "text": "headache",
      "label": "SYMPTOM",
      "start": 14,
      "end": 22
    },
    {
      "text": "since morning",
      "label": "DURATION",
      "start": 23,
      "end": 36
    }
  ],
  "entity_count": 3
}
```

### Batch Prediction Response

**Endpoint**: `POST /batch-predict`

**Request:**
```json
{
  "texts": [
    "severe headache",
    "no fever but cough"
  ]
}
```

**Response:**
```json
{
  "predictions": [
    {
      "text": "severe headache",
      "entities": [
        {
          "text": "severe",
          "label": "SEVERITY",
          "start": 0,
          "end": 6
        },
        {
          "text": "headache",
          "label": "SYMPTOM",
          "start": 7,
          "end": 15
        }
      ],
      "entity_count": 2
    },
    {
      "text": "no fever but cough",
      "entities": [
        {
          "text": "cough",
          "label": "SYMPTOM",
          "start": 13,
          "end": 18
        }
      ],
      "entity_count": 1
    }
  ],
  "total_texts": 2
}
```

## What Happens Behind the Scenes

### Negation Detection
- Negated entities are **automatically removed** from the response
- Example: "no fever" → fever is detected but removed (not in output)
- Scope breakers: "but", "bt", "only", "however" break negation scope

### Stopword Filtering
- Standalone stopwords are **automatically filtered** out
- Example: "very weak" → only "weak" appears (not "very")
- Smart filtering: "high temperature" kept, but "temperature" alone filtered

### Entity Ruler
- 248 patterns applied before NER model
- Ensures consistent recognition of known medical terms

## Example Scenarios

### Scenario 1: Negation
**Input**: `"i dont have vomiting but feel nausea"`

**Output**:
```json
{
  "entities": [
    {
      "text": "nausea",
      "label": "SYMPTOM",
      "start": 30,
      "end": 36
    }
  ],
  "entity_count": 1
}
```
- "vomiting" detected but removed (negated)
- "nausea" kept (after "but" scope breaker)

### Scenario 2: Stopword Filtering
**Input**: `"feverish feeling but temperature is normal"`

**Output**:
```json
{
  "entities": [
    {
      "text": "feverish",
      "label": "SYMPTOM",
      "start": 0,
      "end": 8
    }
  ],
  "entity_count": 1
}
```
- "feeling", "temperature", "normal" filtered as stopwords
- Only "feverish" kept as valid symptom

### Scenario 3: Complex Phrase
**Input**: `"severe lower abdominal pain since yesterday"`

**Output**:
```json
{
  "entities": [
    {
      "text": "severe",
      "label": "SEVERITY",
      "start": 0,
      "end": 6
    },
    {
      "text": "lower abdominal pain",
      "label": "SYMPTOM",
      "start": 7,
      "end": 27
    },
    {
      "text": "since yesterday",
      "label": "DURATION",
      "start": 28,
      "end": 43
    }
  ],
  "entity_count": 3
}
```
- "lower abdominal pain" recognized as complete phrase
- "lower" not separately labeled as SEVERITY

## Benefits of Clean Response

1. **Simpler to consume** - No need to check negation flags
2. **Smaller payload** - Less data transferred
3. **Clear semantics** - Only positive findings in output
4. **Easier integration** - Direct use without post-processing

## API Documentation

Interactive API docs available at: `http://localhost:8001/docs`
