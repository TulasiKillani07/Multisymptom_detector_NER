# Medical NER Model 🏥

A production-ready Named Entity Recognition (NER) system for extracting medical entities from text.

## 📋 Features

- **4 Entity Types**: SYMPTOM, DISEASE, SEVERITY, DURATION
- **5000 Training Sentences**: High-quality annotated data (3000 original + 2000 additional)
- **Drug Recommendation**: Matches entities to 300-drug database
- **Production Ready**: Clean architecture, logging, configuration
- **Advanced Coverage**: Medical terminology, colloquial terms, POS variations, edge cases

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd medical-ner-model

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_md
```

### 2. Train the Model

```bash
python train.py
```

**Training time**: ~5-10 minutes

### 3. Make Predictions

```bash
python predict.py
```

---

## 📁 Project Structure

```
medical-ner-model/
│
├── data/
│   ├── raw/                    # Raw data (drugs.json)
│   └── training/               # Training data (10 JSON files, 3000 sentences)
│
├── src/
│   ├── __init__.py
│   ├── train_ner_model.py     # Training logic
│   ├── inference.py            # Inference logic
│   └── utils.py                # Utility functions
│
├── models/                     # Trained models (created after training)
│   └── medical_ner_model/
│
├── scripts/                    # Data generation & verification scripts
│   ├── generate_training_data.py
│   ├── verify_data.py
│   └── test_offsets.py
│
├── config/
│   └── config.yaml             # Configuration file
│
├── docs/                       # Documentation
│   ├── README.md
│   ├── QUICKSTART.md
│   ├── PROJECT_SUMMARY.md
│   └── ...
│
├── outputs/
│   ├── logs/                   # Training logs
│   └── predictions/            # Prediction outputs
│
├── tests/                      # Unit tests
│
├── notebooks/                  # Jupyter notebooks for exploration
│
├── train.py                    # Main training script
├── predict.py                  # Main prediction script
├── requirements.txt            # Dependencies
├── setup.py                    # Package setup
└── .gitignore
```

---

## 💡 Usage

### Training

```python
from src.train_ner_model import train_ner_model
from src.utils import load_config

# Load configuration
config = load_config()

# Train model
nlp = train_ner_model(config)
```

### Prediction

```python
import spacy

# Load trained model
nlp = spacy.load("models/medical_ner_model")

# Extract entities
doc = nlp("i have severe headache and fever for 3 days")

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

## ⚙️ Configuration

Edit `config/config.yaml` to customize:

- **Model parameters**: iterations, batch size, dropout
- **Entity labels**: add/remove entity types
- **Paths**: data, models, outputs
- **Training data files**: select which files to use

---

## 📊 Data

### Training Data (5000 sentences)

#### Original Dataset (3000 sentences):
| File | Sentences | Entity Types |
|------|-----------|--------------|
| single_symptom.json | 300 | SYMPTOM |
| multiple_symptoms.json | 300 | SYMPTOM (2-3) |
| symptom_duration.json | 300 | SYMPTOM, DURATION |
| symptom_severity.json | 300 | SEVERITY, SYMPTOM |
| symptom_severity_duration.json | 300 | SEVERITY, SYMPTOM, DURATION |
| disease_based.json | 300 | DISEASE |
| disease_symptom.json | 300 | DISEASE, SYMPTOM |
| disease_symptom_duration.json | 300 | DISEASE, SYMPTOM, DURATION |
| question_style.json | 300 | SYMPTOM/DISEASE |
| combined_complex.json | 300 | ALL 4 TYPES |

#### Additional Dataset (2000 sentences):
| File | Sentences | Description |
|------|-----------|-------------|
| pos_variations.json | 500 | Noun/verb/adjective forms, tense variations, questions, slang |
| medical_terminology.json | 500 | Medical terms (cephalgia, pyrexia, dyspnea, etc.) |
| colloquial_similarity.json | 500 | Colloquial terms (feverish, throwing up, breathless, etc.) |
| edge_cases.json | 500 | Complex scenarios, multiple entities, symptom with location |

### Statistics

- **485 unique symptoms** from 300 drugs
- **427 unique diseases** from drug indications
- **100% entity offset accuracy**
- **<5% duplicate rate**
- **2,647 SYMPTOM entities** across all files
- **527 DISEASE entities** across all files

### Important Notes

⚠️ **Negation Handling**: Negations (e.g., "I don't have fever") are NOT included in training data. They will be handled through code-based preprocessing/post-processing for better reliability.

---

## 🧪 Testing

```bash
# Verify training data
python scripts/verify_data.py

# Run unit tests
pytest tests/

# Test with sample queries
python predict.py
```

---

## 📈 Model Performance

- **Base Model**: en_core_web_md (spaCy)
- **Training Iterations**: 30
- **Dropout**: 0.5
- **Training Time**: ~5-10 minutes
- **Model Size**: ~45MB

---

## 🔧 Development

### Generate New Training Data

```bash
python scripts/generate_training_data.py
```

### Verify Data Quality

```bash
python scripts/verify_data.py
```

### Run Tests

```bash
pytest tests/ -v --cov=src
```

---

## 📚 Documentation

- **Quick Start**: `docs/QUICKSTART.md`
- **Project Summary**: `docs/PROJECT_SUMMARY.md`
- **Workflow**: `docs/WORKFLOW.md`
- **Completion Report**: `docs/COMPLETION_REPORT.md`

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

---

## 📄 License

MIT License - see LICENSE file for details

---

## 🎯 Next Steps

1. ✅ Train the model: `python train.py`
2. ✅ Test predictions: `python predict.py`
3. ✅ Integrate into your application
4. ✅ Deploy to production

---

## 📞 Support

For issues or questions:
- Check `docs/` folder for detailed documentation
- Run `python scripts/verify_data.py` to validate data
- Review sample queries in `predict.py`

---

**Status**: ✅ Production Ready

**Version**: 1.0.0

**Last Updated**: April 2026
