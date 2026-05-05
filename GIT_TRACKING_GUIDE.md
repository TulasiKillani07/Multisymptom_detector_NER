# Git Tracking Guide

## ✅ Files TO Track (Important)

### Core Application
- ✅ `api.py` - FastAPI application
- ✅ `predict.py` - Prediction script
- ✅ `train_model.py` - Model training script
- ✅ `requirements.txt` - Python dependencies
- ✅ `README.md` - Project documentation

### Source Code
- ✅ `src/` - All source code
  - `src/train_ner_model_v2.py`
  - `src/inference.py`
  - `src/utils.py`
  - `src/__init__.py`

### Configuration
- ✅ `config/config.yaml` - Model configuration

### Patterns
- ✅ `patterns/` - All pattern files
  - `patterns/entity_ruler_patterns.json` ⭐ (Important!)
  - `patterns/abbreviations.json`
  - `patterns/body_location.json`
  - `patterns/colloquial_terms.json`
  - `patterns/duration_patterns.json`
  - `patterns/medical_terms.json`
  - `patterns/phrase_normalization.json`
  - `patterns/severity_normalization.json`
  - `patterns/README.md`

### Training Data
- ✅ `data/training/` - All training data
  - `data/training/final_training_data.json` ⭐
  - `data/training/natural_language_data.json`
  - `data/training/complex_context_training.json`
  - `data/training/correction_training.json`
  - `data/training/final_corrections.json`
  - `data/training/negative_examples.json`
  - `data/training/README.md`

### Drug Data
- ✅ `data/raw/drug_data.json` ⭐ (Source data)
- ✅ `data/raw/drugs.json`

### Documentation
- ✅ `docs/` - All documentation
  - `docs/README.md`
  - `docs/INDEX.md`
  - `docs/PROJECT_SUMMARY.md`
  - `docs/QUICKSTART.md`
  - `docs/WORKFLOW.md`
  - `docs/COMPLETION_REPORT.md`
  - `docs/TRAINING_DATA_SUMMARY.md`

### Scripts (Production)
- ✅ `scripts/` - Important scripts
  - Keep scripts that are part of the workflow
  - Remove temporary/test scripts

---

## ❌ Files NOT to Track (Ignored)

### Python Cache
- ❌ `__pycache__/` - Python bytecode cache
- ❌ `*.pyc`, `*.pyo` - Compiled Python files

### Virtual Environment
- ❌ `venv/` - Virtual environment (large, can be recreated)
- ❌ `env/`, `ENV/` - Alternative venv names

### Model Binaries (Large Files)
- ❌ `models/medical_ner_model/ner/model` - Large binary
- ❌ `models/medical_ner_model/parser/model`
- ❌ `models/medical_ner_model/senter/model`
- ❌ `models/medical_ner_model/tagger/model`
- ❌ `models/medical_ner_model/tok2vec/model`
- ❌ `models/medical_ner_model/lemmatizer/lookups/lookups.bin`
- ❌ `models/medical_ner_model/vocab/lookups.bin`

**Note**: Model can be retrained from training data

### Backup Files
- ❌ `data/raw/*_before_*.json` - Backup files
- ❌ `data/raw/*_old_*.json` - Old versions
- ❌ `data/raw/drug_data_before_clean.json`
- ❌ `data/raw/drug_data_before_dedup.json`
- ❌ `data/raw/drug_data_before_deep_clean.json`
- ❌ `data/raw/drug_data_before_final_cleanup.json`
- ❌ `data/raw/drug_data_before_final_fix.json`
- ❌ `data/raw/drug_data_before_normalization.json`
- ❌ `data/raw/drug_data_before_structure_fix.json`
- ❌ `data/raw/drug_data_before_symptom_fix.json`
- ❌ `data/raw/drug_data_old_string_format.json`
- ❌ `data/raw/drug_data_old_unnormalized.json`
- ❌ `data/raw/drugs_before_merge.json`

### Generated Files
- ❌ `drugs_for_mongodb.csv` - Can be regenerated from drug_data.json
- ❌ `*.log` - Log files
- ❌ `*.tmp` - Temporary files

### Test Files
- ❌ `test_fixes.py` - Temporary test script
- ❌ `test_drug_matching_queries.py` - Temporary test script
- ❌ `test_pipeline.py` - Test script
- ❌ `verify_*.py` - Verification scripts

### Utility Scripts (Temporary)
- ❌ `convert_to_csv.py` - One-time use
- ❌ `import_to_mongodb.py` - One-time use
- ❌ `cleanup_files.py` - One-time use
- ❌ `install_dependencies.py` - Can be replaced with pip

### Documentation (Optional)
- ❌ `FIXES_APPLIED.md` - Temporary fixes log
- ❌ `API_RESPONSE_FORMAT.md` - Can be in docs/
- ❌ `MONGODB_IMPORT_GUIDE.md` - One-time use
- ❌ `CSV_GENERATION_SUMMARY.md` - One-time use
- ❌ `DRUG_MATCHING_QUERIES.md` - Can be in docs/
- ❌ `GIT_TRACKING_GUIDE.md` - This file (optional)

### IDE & OS
- ❌ `.vscode/` - VS Code settings
- ❌ `.idea/` - PyCharm settings
- ❌ `.DS_Store` - macOS files
- ❌ `Thumbs.db` - Windows files

### Environment
- ❌ `.env` - Environment variables (may contain secrets)
- ❌ `.env.local` - Local environment

---

## 📊 Repository Size Estimate

### With Model Binaries: ~500MB
- Model files: ~400MB
- Training data: ~50MB
- Source code: ~5MB
- Patterns: ~1MB

### Without Model Binaries: ~60MB ✅ (Recommended)
- Training data: ~50MB
- Source code: ~5MB
- Patterns: ~1MB
- Documentation: ~2MB
- Drug data: ~2MB

---

## 🚀 Recommended Git Workflow

### Initial Setup
```bash
# Initialize git (if not already)
git init

# Add .gitignore
git add .gitignore

# Add important files
git add api.py predict.py train_model.py requirements.txt README.md
git add src/ config/ patterns/ data/training/ docs/
git add data/raw/drug_data.json data/raw/drugs.json

# Commit
git commit -m "Initial commit: Medical NER API with training data"
```

### Check What's Tracked
```bash
# See what will be committed
git status

# See what's ignored
git status --ignored
```

### Clean Up (Remove tracked files that should be ignored)
```bash
# Remove from git but keep locally
git rm --cached venv/ -r
git rm --cached __pycache__/ -r
git rm --cached models/medical_ner_model/ner/model
git rm --cached drugs_for_mongodb.csv
git rm --cached test_fixes.py
git rm --cached convert_to_csv.py

# Commit changes
git commit -m "Update .gitignore and remove unnecessary files"
```

---

## 📝 Notes

### Model Files
- **Not tracked** because they're large (~400MB)
- Can be **retrained** from training data using:
  ```bash
  python train_model.py
  ```

### CSV Files
- **Not tracked** because they can be regenerated:
  ```bash
  python convert_to_csv.py
  ```

### Backup Files
- **Not tracked** because they're temporary
- Keep only the final cleaned version

### Test Scripts
- **Not tracked** because they're temporary
- Move important tests to a proper `tests/` directory if needed

---

## ✅ Final Checklist

Before committing:
- [ ] `.gitignore` is in place
- [ ] No `venv/` or `__pycache__/` tracked
- [ ] No model binaries tracked
- [ ] No backup files tracked
- [ ] No temporary test files tracked
- [ ] All important source code tracked
- [ ] All training data tracked
- [ ] All patterns tracked
- [ ] Documentation tracked

---

**Repository is now clean and ready for Git!** 🎉
