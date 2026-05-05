# Medical NER Model - Training & Inference

## 🎯 Project Overview

This project trains a custom Named Entity Recognition (NER) model using spaCy to extract medical entities from text used by Medical Representatives (MRs), Doctors, and Pharma Companies.

### Entity Types

The model recognizes 4 entity types:

| Entity | Description | Examples |
|--------|-------------|----------|
| **SYMPTOM** | Physical symptoms | fever, headache, cough, chest pain, dizziness |
| **DISEASE** | Medical conditions/diseases | diabetes, hypertension, asthma, arthritis |
| **SEVERITY** | Intensity descriptors | mild, moderate, severe, acute, chronic |
| **DURATION** | Time periods | 3 days, 2 weeks, since morning, for a long time |

---

## 📁 Project Structure

```
.
├── drugs.json                          # Database of 300 drugs
├── generate_training_data.py           # Script to generate training data
├── train_ner_model.py                  # Script to train the NER model
├── inference.py                        # Script for inference and drug recommendation
├── README.md                           # This file
│
├── Training Data (10 files, 3000 sentences total):
│   ├── single_symptom.json             # 300 sentences - SYMPTOM only
│   ├── multiple_symptoms.json          # 300 sentences - Multiple SYMPTOM
│   ├── symptom_duration.json           # 300 sentences - SYMPTOM + DURATION
│   ├── symptom_severity.json           # 300 sentences - SEVERITY + SYMPTOM
│   ├── symptom_severity_duration.json  # 300 sentences - SEVERITY + SYMPTOM + DURATION
│   ├── disease_based.json              # 300 sentences - DISEASE only
│   ├── disease_symptom.json            # 300 sentences - DISEASE + SYMPTOM
│   ├── disease_symptom_duration.json   # 300 sentences - DISEASE + SYMPTOM + DURATION
│   ├── question_style.json             # 300 sentences - Question format
│   └── combined_complex.json           # 300 sentences - All 4 entity types
│
└── medical_ner_model/                  # Trained model (created after training)
```

---

## 🚀 Setup & Installation

### 1. Install Dependencies

```bash
pip install spacy
python -m spacy download en_core_web_md
```

### 2. Generate Training Data

```bash
python generate_training_data.py
```

**Output:**
- 10 JSON files with 3000 annotated sentences
- Extracted from 300 drugs in `drugs.json`
- 485 unique symptoms
- 427 unique diseases

### 3. Train the NER Model

```bash
python train_ner_model.py
```

**Training Details:**
- Base model: `en_core_web_md`
- Training iterations: 30
- Training time: ~5-10 minutes
- Output: `medical_ner_model/` directory

### 4. Run Inference

```bash
python inference.py
```

---

## 📊 Training Data Statistics

| File | Sentences | Entity Types |
|------|-----------|--------------|
| single_symptom.json | 300 | SYMPTOM |
| multiple_symptoms.json | 300 | SYMPTOM (2-3 per sentence) |
| symptom_duration.json | 300 | SYMPTOM, DURATION |
| symptom_severity.json | 300 | SEVERITY, SYMPTOM |
| symptom_severity_duration.json | 300 | SEVERITY, SYMPTOM, DURATION |
| disease_based.json | 300 | DISEASE |
| disease_symptom.json | 300 | DISEASE, SYMPTOM |
| disease_symptom_duration.json | 300 | DISEASE, SYMPTOM, DURATION |
| question_style.json | 300 | SYMPTOM or DISEASE |
| combined_complex.json | 300 | DISEASE, SEVERITY, SYMPTOM, DURATION |
| **TOTAL** | **3000** | **All combinations** |

---

## 💡 Usage Examples

### Example 1: Extract Entities

```python
import spacy

# Load the trained model
nlp = spacy.load("./medical_ner_model")

# Process text
text = "i have severe headache and fever for 3 days"
doc = nlp(text)

# Extract entities
for ent in doc.ents:
    print(f"{ent.text:20} → {ent.label_}")
```

**Output:**
```
severe               → SEVERITY
headache             → SYMPTOM
fever                → SYMPTOM
3 days               → DURATION
```

### Example 2: Drug Recommendation

```python
from inference import load_model, load_drugs_database, process_query

# Load model and database
nlp = load_model()
drugs_db = load_drugs_database()

# Process query
query = "i have diabetes and high blood pressure"
entities, matching_drugs = process_query(nlp, drugs_db, query)

# Results:
# Entities: DISEASE: diabetes, high blood pressure
# Matching drugs: Metformin, Lisinopril, Amlodipine, etc.
```

---

## 🧪 Sample Queries

The model can handle various query formats:

```
✅ "i have fever and headache for 3 days"
✅ "suffering from severe chest pain since yesterday"
✅ "i have diabetes and high blood pressure"
✅ "what medicine for mild cough?"
✅ "i have asthma with acute shortness of breath for 1 week"
✅ "diagnosed with hypertension and experiencing dizziness"
```

---

## 📝 Training Data Format

Each training example follows this structure:

```json
{
  "text": "i have severe fever for 3 days",
  "entities": [
    {"start": 7, "end": 13, "label": "SEVERITY"},
    {"start": 14, "end": 19, "label": "SYMPTOM"},
    {"start": 24, "end": 30, "label": "DURATION"}
  ]
}
```

**Key Rules:**
- Character offsets (start, end) are 100% accurate
- Multi-word entities are single spans (e.g., "chest pain" → one SYMPTOM)
- No duplicate sentences
- Lowercase text for natural user input
- Context words like "relief" are not labeled

---

## 🔧 Customization

### Add More Training Data

1. Edit `generate_training_data.py`
2. Add new templates to any category
3. Regenerate: `python generate_training_data.py`
4. Retrain: `python train_ner_model.py`

### Adjust Training Parameters

In `train_ner_model.py`:
```python
N_ITER = 30  # Increase for better accuracy
MODEL_NAME = "en_core_web_lg"  # Use larger model
```

### Add New Entity Types

1. Update `generate_training_data.py` with new entity type
2. Add to labels in `train_ner_model.py`:
   ```python
   labels = ["SYMPTOM", "DISEASE", "SEVERITY", "DURATION", "DOSAGE"]
   ```

---

## 📈 Model Performance

The model is trained on:
- **3000 sentences** with diverse patterns
- **485 unique symptoms** from 300 drugs
- **427 unique diseases** from drug indications
- **8 severity levels** (mild, moderate, severe, etc.)
- **10 duration patterns** (days, weeks, months, etc.)

Expected performance:
- High accuracy on symptom extraction
- Good performance on disease recognition
- Reliable severity and duration detection

---

## 🎓 How It Works

### 1. Data Generation
- Extracts symptoms from `drugs.json` → `symptoms` field
- Extracts diseases from `drugs.json` → `indications` field
- Filters out purpose phrases (relief, reduction, etc.)
- Generates 3000 synthetic sentences with accurate annotations

### 2. Model Training
- Loads `en_core_web_md` as base model
- Adds custom NER labels (SYMPTOM, DISEASE, SEVERITY, DURATION)
- Trains for 30 iterations with dropout=0.5
- Saves trained model to `medical_ner_model/`

### 3. Inference
- Loads trained model
- Extracts entities from user query
- Matches entities against drugs database
- Returns relevant drug recommendations

---

## 🐛 Troubleshooting

### Error: "Can't find model 'en_core_web_md'"
```bash
python -m spacy download en_core_web_md
```

### Error: "No module named 'spacy'"
```bash
pip install spacy
```

### Low accuracy on custom terms
- Add more training examples with those terms
- Increase training iterations (N_ITER)
- Use a larger base model (en_core_web_lg)

---

## 📚 References

- [spaCy Documentation](https://spacy.io/)
- [spaCy NER Training](https://spacy.io/usage/training#ner)
- [Custom NER Models](https://spacy.io/usage/linguistic-features#named-entities)

---

## 📄 License

This project is for educational and research purposes.

---

## 👥 Contributors

Medical NER Model Training System

---

## 🔮 Future Enhancements

- [ ] Add DOSAGE entity type
- [ ] Add DRUG entity type
- [ ] Implement confidence scores
- [ ] Add model evaluation metrics
- [ ] Create REST API for inference
- [ ] Add support for multiple languages
- [ ] Implement active learning for continuous improvement

---

**Happy Training! 🚀**
