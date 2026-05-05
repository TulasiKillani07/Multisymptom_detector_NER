# Quick Start Guide - Medical NER Model

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.7 or higher
- pip package manager

---

## Step 1: Install Dependencies (2 minutes)

```bash
# Install spaCy
pip install spacy

# Download the base model
python -m spacy download en_core_web_md
```

---

## Step 2: Verify Training Data (30 seconds)

```bash
python verify_data.py
```

**Expected Output:**
```
✅ Successfully verified: 10/10 files
✅ Total sentences: 3000
✅ Ready for training!
```

---

## Step 3: Train the Model (5-10 minutes)

```bash
python train_ner_model.py
```

**What happens:**
- Loads `en_core_web_md` base model
- Trains on 3000 sentences for 30 iterations
- Saves model to `medical_ner_model/` directory

**Expected Output:**
```
🚀 Starting training for 30 iterations...
Iteration 5/30 - Loss: 45.2341
Iteration 10/30 - Loss: 23.1234
...
✅ Training completed!
💾 Model saved to: medical_ner_model
```

---

## Step 4: Test the Model (1 minute)

```bash
python inference.py
```

**What happens:**
- Loads trained model
- Tests with 5 sample queries
- Enters interactive mode

**Sample Output:**
```
Query: i have fever and headache for 3 days
======================================================================

📋 Extracted Entities:
  SYMPTOM      : fever, headache
  DURATION     : 3 days

💊 Found 15 matching drugs:
1. Paracetamol (Tylenol)
   Class: Analgesic/Antipyretic
   Form: Tablet, Syrup, Suppository
   For: fever, headache, mild pain...
```

---

## Step 5: Use in Your Code

```python
import spacy

# Load the trained model
nlp = spacy.load("./medical_ner_model")

# Process user query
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

---

## 🎯 Try These Queries

In interactive mode, try:

```
i have fever and headache for 3 days
suffering from severe chest pain since yesterday
i have diabetes and high blood pressure
what medicine for mild cough?
i have asthma with acute shortness of breath for 1 week
```

---

## 📁 Project Structure

```
.
├── drugs.json                    # 300 drugs database
├── generate_training_data.py     # Data generation script
├── train_ner_model.py            # Training script
├── inference.py                  # Inference & testing
├── verify_data.py                # Data validation
│
├── Training Data (10 files):
│   ├── single_symptom.json
│   ├── multiple_symptoms.json
│   ├── symptom_duration.json
│   ├── symptom_severity.json
│   ├── symptom_severity_duration.json
│   ├── disease_based.json
│   ├── disease_symptom.json
│   ├── disease_symptom_duration.json
│   ├── question_style.json
│   └── combined_complex.json
│
└── medical_ner_model/            # Trained model (after training)
```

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

### Error: "Model not found"
Make sure you've run `python train_ner_model.py` first.

---

## 📊 What You Get

✅ **3000 training sentences** with accurate annotations
✅ **4 entity types**: SYMPTOM, DISEASE, SEVERITY, DURATION
✅ **485 unique symptoms** from 300 drugs
✅ **427 unique diseases** from drug indications
✅ **Drug recommendation** based on extracted entities

---

## 🎓 Entity Types Explained

| Entity | Description | Examples |
|--------|-------------|----------|
| **SYMPTOM** | Physical symptoms | fever, headache, cough, chest pain |
| **DISEASE** | Medical conditions | diabetes, hypertension, asthma |
| **SEVERITY** | Intensity level | mild, moderate, severe, acute, chronic |
| **DURATION** | Time period | 3 days, 2 weeks, since morning |

---

## 💡 Usage Examples

### Example 1: Simple Query
```
Input:  "i have fever"
Output: SYMPTOM: fever
Drugs:  Paracetamol, Ibuprofen, Aspirin
```

### Example 2: Complex Query
```
Input:  "i have diabetes with severe headache for 3 days"
Output: DISEASE: diabetes
        SEVERITY: severe
        SYMPTOM: headache
        DURATION: 3 days
Drugs:  Metformin (diabetes), Paracetamol (headache)
```

### Example 3: Question Format
```
Input:  "what medicine for mild cough?"
Output: SEVERITY: mild
        SYMPTOM: cough
Drugs:  Dextromethorphan, Codeine
```

---

## 📚 Next Steps

1. ✅ **Read README.md** for detailed documentation
2. ✅ **Check PROJECT_SUMMARY.md** for complete overview
3. ✅ **Customize** by editing `generate_training_data.py`
4. ✅ **Integrate** into your application

---

## 🎉 You're Ready!

Your medical NER model is now trained and ready to use!

**Total Time**: ~15 minutes from start to finish

**Questions?** Check the README.md for detailed documentation.

---

**Happy Coding! 🚀**
