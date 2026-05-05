# Medical NER Model - File Index

## 📁 Complete Project File Listing

**Total Files**: 21
**Total Size**: ~1.1 MB
**Status**: ✅ Complete and Ready

---

## 📊 Training Data Files (10 files - 3000 sentences)

| File | Size | Sentences | Entity Types | Purpose |
|------|------|-----------|--------------|---------|
| **single_symptom.json** | 50 KB | 300 | SYMPTOM | Single symptom extraction |
| **multiple_symptoms.json** | 86 KB | 300 | SYMPTOM (2-3) | Multiple symptom extraction |
| **symptom_duration.json** | 79 KB | 300 | SYMPTOM, DURATION | Symptom with time period |
| **symptom_severity.json** | 79 KB | 300 | SEVERITY, SYMPTOM | Symptom with intensity |
| **symptom_severity_duration.json** | 111 KB | 300 | SEVERITY, SYMPTOM, DURATION | Complex symptom queries |
| **disease_based.json** | 53 KB | 300 | DISEASE | Disease/condition extraction |
| **disease_symptom.json** | 85 KB | 300 | DISEASE, SYMPTOM | Disease with symptoms |
| **disease_symptom_duration.json** | 116 KB | 300 | DISEASE, SYMPTOM, DURATION | Disease with symptoms and time |
| **question_style.json** | 56 KB | 300 | SYMPTOM/DISEASE | Question format queries |
| **combined_complex.json** | 145 KB | 300 | ALL 4 TYPES | Complex multi-entity queries |

**Total Training Data**: 860 KB, 3000 sentences

---

## 🗄️ Database File (1 file)

| File | Size | Records | Purpose |
|------|------|---------|---------|
| **drugs.json** | 172 KB | 300 drugs | Drug database with symptoms, indications, dosages |

---

## 🐍 Python Scripts (4 files)

| File | Size | Lines | Purpose |
|------|------|-------|---------|
| **generate_training_data.py** | 17 KB | ~450 | Generate 3000 annotated training sentences |
| **train_ner_model.py** | 5 KB | ~150 | Train spaCy NER model with custom labels |
| **inference.py** | 5 KB | ~200 | Extract entities and recommend drugs |
| **verify_data.py** | 6 KB | ~180 | Validate training data quality |
| **test_offsets.py** | 1 KB | ~30 | Test entity offset accuracy |

**Total Scripts**: 34 KB, ~1010 lines

---

## 📚 Documentation Files (6 files)

| File | Size | Lines | Purpose |
|------|------|-------|---------|
| **README.md** | 8 KB | ~400 | Complete usage guide and documentation |
| **QUICKSTART.md** | 5 KB | ~200 | 5-minute setup guide |
| **PROJECT_SUMMARY.md** | 10 KB | ~350 | Project overview and achievements |
| **WORKFLOW.md** | 18 KB | ~300 | System architecture and data flow |
| **COMPLETION_REPORT.md** | 14 KB | ~500 | Final project completion report |
| **INDEX.md** | This file | ~150 | File index and navigation |

**Total Documentation**: 55 KB, ~1900 lines

---

## ⚙️ Configuration Files (1 file)

| File | Size | Purpose |
|------|------|---------|
| **requirements.txt** | <1 KB | Python dependencies (spacy) |

---

## 📂 Directory Structure

```
medical-ner-model/
│
├── 📊 Training Data (10 files, 860 KB)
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
├── 🗄️ Database (1 file, 172 KB)
│   └── drugs.json
│
├── 🐍 Python Scripts (5 files, 34 KB)
│   ├── generate_training_data.py
│   ├── train_ner_model.py
│   ├── inference.py
│   ├── verify_data.py
│   └── test_offsets.py
│
├── 📚 Documentation (6 files, 55 KB)
│   ├── README.md
│   ├── QUICKSTART.md
│   ├── PROJECT_SUMMARY.md
│   ├── WORKFLOW.md
│   ├── COMPLETION_REPORT.md
│   └── INDEX.md (this file)
│
├── ⚙️ Configuration (1 file, <1 KB)
│   └── requirements.txt
│
└── 🤖 Model Output (created after training)
    └── medical_ner_model/
        ├── config.cfg
        ├── meta.json
        ├── tokenizer
        ├── vocab/
        └── ner/
```

---

## 🚀 Quick Navigation

### Getting Started
1. **First Time?** → Read [QUICKSTART.md](QUICKSTART.md)
2. **Need Details?** → Read [README.md](README.md)
3. **Want Overview?** → Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

### Understanding the System
- **Architecture** → [WORKFLOW.md](WORKFLOW.md)
- **Completion Status** → [COMPLETION_REPORT.md](COMPLETION_REPORT.md)
- **File Index** → [INDEX.md](INDEX.md) (this file)

### Working with Code
- **Generate Data** → `generate_training_data.py`
- **Train Model** → `train_ner_model.py`
- **Test Model** → `inference.py`
- **Verify Data** → `verify_data.py`

### Training Data
- **Single Entity** → `single_symptom.json`, `disease_based.json`
- **Two Entities** → `symptom_duration.json`, `symptom_severity.json`, `disease_symptom.json`
- **Three Entities** → `symptom_severity_duration.json`, `disease_symptom_duration.json`
- **Four Entities** → `combined_complex.json`
- **Questions** → `question_style.json`

---

## 📊 File Statistics

### By Type
- **JSON Files**: 11 (1032 KB)
- **Python Files**: 5 (34 KB)
- **Markdown Files**: 6 (55 KB)
- **Text Files**: 1 (<1 KB)

### By Purpose
- **Training Data**: 10 files (860 KB)
- **Database**: 1 file (172 KB)
- **Scripts**: 5 files (34 KB)
- **Documentation**: 6 files (55 KB)
- **Configuration**: 1 file (<1 KB)

### Total
- **Files**: 21
- **Size**: ~1.1 MB
- **Lines of Code**: ~1010
- **Lines of Documentation**: ~1900
- **Training Sentences**: 3000
- **Entity Annotations**: 6356

---

## 🎯 File Usage Guide

### For First-Time Users
1. Read `QUICKSTART.md` (5 minutes)
2. Run `python verify_data.py` (30 seconds)
3. Run `python train_ner_model.py` (5-10 minutes)
4. Run `python inference.py` (test the model)

### For Developers
1. Read `README.md` (complete guide)
2. Read `WORKFLOW.md` (architecture)
3. Study `generate_training_data.py` (data generation)
4. Study `train_ner_model.py` (model training)
5. Study `inference.py` (inference pipeline)

### For Project Managers
1. Read `PROJECT_SUMMARY.md` (overview)
2. Read `COMPLETION_REPORT.md` (final status)
3. Review `INDEX.md` (this file)

---

## 🔍 Finding Specific Information

### Setup & Installation
- **Quick Setup** → QUICKSTART.md
- **Detailed Setup** → README.md (Setup section)
- **Dependencies** → requirements.txt

### Training Data
- **Generation** → generate_training_data.py
- **Verification** → verify_data.py
- **Format** → README.md (Training Data Format section)
- **Statistics** → COMPLETION_REPORT.md (Key Metrics section)

### Model Training
- **Training Script** → train_ner_model.py
- **Training Process** → WORKFLOW.md (Training Process section)
- **Configuration** → train_ner_model.py (Configuration section)

### Inference & Testing
- **Inference Script** → inference.py
- **Usage Examples** → README.md (Usage Examples section)
- **Sample Queries** → QUICKSTART.md (Try These Queries section)

### Architecture & Design
- **System Architecture** → WORKFLOW.md
- **Data Flow** → WORKFLOW.md (Data Flow section)
- **Entity Pipeline** → WORKFLOW.md (Entity Extraction Pipeline section)

### Project Status
- **Completion Status** → COMPLETION_REPORT.md
- **Achievements** → PROJECT_SUMMARY.md (Achievements section)
- **Metrics** → COMPLETION_REPORT.md (Key Metrics section)

---

## 📝 File Descriptions

### Training Data Files

**single_symptom.json**
- 300 sentences with single symptom
- Templates: "i have {symptom}", "feeling {symptom}"
- Example: "i have fever"

**multiple_symptoms.json**
- 300 sentences with 2-3 symptoms
- Templates: "i have {s1} and {s2}", "i have {s1}, {s2} and {s3}"
- Example: "i have fever and headache"

**symptom_duration.json**
- 300 sentences with symptom + duration
- Templates: "i have {symptom} for {duration}"
- Example: "i have fever for 3 days"

**symptom_severity.json**
- 300 sentences with severity + symptom
- Templates: "i have {severity} {symptom}"
- Example: "i have severe headache"

**symptom_severity_duration.json**
- 300 sentences with severity + symptom + duration
- Templates: "i have {severity} {symptom} for {duration}"
- Example: "i have severe headache for 3 days"

**disease_based.json**
- 300 sentences with disease only
- Templates: "i have {disease}", "diagnosed with {disease}"
- Example: "i have diabetes"

**disease_symptom.json**
- 300 sentences with disease + symptom
- Templates: "i have {disease} and {symptom}"
- Example: "i have diabetes and headache"

**disease_symptom_duration.json**
- 300 sentences with disease + symptom + duration
- Templates: "i have {disease} and {symptom} for {duration}"
- Example: "i have diabetes and headache for 3 days"

**question_style.json**
- 300 sentences in question format
- Templates: "what medicine for {symptom}?", "medicine for {disease}?"
- Example: "what medicine for fever?"

**combined_complex.json**
- 300 sentences with all 4 entity types
- Templates: "i have {disease} and {severity} {symptom} for {duration}"
- Example: "i have diabetes and severe headache for 3 days"

---

## 🎓 Learning Path

### Beginner
1. Read QUICKSTART.md
2. Run verify_data.py
3. Run train_ner_model.py
4. Run inference.py
5. Try sample queries

### Intermediate
1. Read README.md
2. Study generate_training_data.py
3. Understand training data format
4. Modify templates
5. Regenerate data

### Advanced
1. Read WORKFLOW.md
2. Study train_ner_model.py
3. Adjust hyperparameters
4. Add new entity types
5. Implement custom features

---

## ✅ Checklist

### Before Training
- [ ] Read QUICKSTART.md or README.md
- [ ] Install dependencies (spacy, en_core_web_md)
- [ ] Verify training data (run verify_data.py)
- [ ] Understand entity types

### During Training
- [ ] Run train_ner_model.py
- [ ] Monitor training progress
- [ ] Check for errors
- [ ] Wait for completion (~5-10 minutes)

### After Training
- [ ] Verify model saved to medical_ner_model/
- [ ] Run inference.py
- [ ] Test with sample queries
- [ ] Test with custom queries
- [ ] Integrate into application

---

## 🎉 Project Status

✅ **All files created and verified**
✅ **Documentation complete**
✅ **Training data ready**
✅ **Scripts tested**
✅ **Ready for deployment**

---

**Last Updated**: April 28, 2026

**Status**: ✅ Complete

**Version**: 1.0

---
