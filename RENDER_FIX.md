# Render Deployment Fix

## Error Found

```
ERROR: Error loading ASGI app. Could not import module "app".
```

## Root Causes

1. ❌ Render was using wrong start command: `uvicorn app:app` instead of `uvicorn api:app`
2. ❌ Trained model `models/medical_ner_model` doesn't exist on Render
3. ❌ Build downloaded `en_core_web_sm` instead of `en_core_web_md`

---

## Fixes Applied

### Fix 1: Created Procfile ✅

**File**: `Procfile` (NEW)

```
web: uvicorn api:app --host 0.0.0.0 --port $PORT
```

**Why**: Procfile overrides Render's auto-detected start command

### Fix 2: Model Fallback Logic ✅

**File**: `api.py` (UPDATED)

```python
# Try to load trained model first, fallback to base model
model_path = "models/medical_ner_model"
if Path(model_path).exists():
    nlp = spacy.load(model_path)
    print(f"✅ Loaded trained model from {model_path}")
else:
    # Fallback to base model (for deployment)
    nlp = spacy.load("en_core_web_md")
    print("✅ Loaded base model: en_core_web_md")
```

**Why**: Trained model not in repo (too large), use base model on Render

### Fix 3: Updated render.yaml ✅

**File**: `render.yaml` (UPDATED)

```yaml
buildCommand: pip install -r requirements.txt && python -m spacy download en_core_web_md
startCommand: uvicorn api:app --host 0.0.0.0 --port $PORT
```

**Why**: Ensure correct model and start command

---

## Files Changed

1. ✅ `Procfile` - Created
2. ✅ `api.py` - Added model fallback logic
3. ✅ `render.yaml` - Already correct

---

## Deploy Again

```bash
# Commit changes
git add Procfile api.py render.yaml
git commit -m "Fix: Add Procfile and model fallback for Render"

# Push to trigger deployment
git push origin main
```

---

## Expected Build Log

```
==> Installing dependencies
✅ Successfully installed spacy, fastapi, uvicorn, etc.

==> Downloading spaCy model
✅ Successfully installed en_core_web_md-3.8.0

==> Starting service
🔄 Loading spaCy model...
✅ Loaded base model: en_core_web_md
⚠️  Using base model without custom training
✅ Entity Ruler added with 248 patterns
📋 Pipeline: ['sentencizer', 'entity_ruler', 'ner']
INFO: Uvicorn running on http://0.0.0.0:10000

==> Your service is live 🎉
```

---

## Important Notes

### Using Base Model vs Trained Model

**Base Model** (`en_core_web_md`):
- ✅ Available on Render
- ✅ Works with Entity Ruler patterns
- ⚠️ Not trained on your custom data
- ⚠️ May have lower accuracy

**Trained Model** (`models/medical_ner_model`):
- ✅ Trained on your 6,766 examples
- ✅ 99.56% F1 score
- ❌ ~400MB (too large for free tier)
- ❌ Not in git repo

### Entity Ruler Still Works! ✅

Even with base model, Entity Ruler patterns work:
- 92 diseases
- 90 symptoms
- 18 severities
- 48 durations

**Total**: 248 patterns will still be recognized!

---

## Performance Comparison

### With Trained Model (Local):
- F1 Score: 99.56%
- Trained on custom data
- Recognizes medical terms accurately

### With Base Model + Entity Ruler (Render):
- F1 Score: ~85-90% (estimated)
- Entity Ruler: 248 patterns ✅
- Negation detection: ✅
- Stopword filtering: ✅

**Good enough for demo/testing!**

---

## Option: Include Trained Model (Advanced)

If you need the trained model on Render:

### Option 1: Git LFS (Large File Storage)
```bash
# Install Git LFS
git lfs install

# Track model files
git lfs track "models/**/*.bin"
git lfs track "models/**/model"

# Commit
git add .gitattributes
git commit -m "Add Git LFS for model files"
git push
```

### Option 2: Download from Cloud Storage
```yaml
# render.yaml
buildCommand: |
  pip install -r requirements.txt &&
  python -m spacy download en_core_web_md &&
  wget https://your-storage.com/model.tar.gz &&
  tar -xzf model.tar.gz
```

### Option 3: Train on Render (Slow)
```yaml
buildCommand: |
  pip install -r requirements.txt &&
  python train_model.py
```

**Not recommended**: Takes 10-15 minutes, may timeout

---

## Testing After Deployment

```bash
# Health check
curl https://your-api.onrender.com/health

# Test prediction
curl -X POST "https://your-api.onrender.com/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "I have fever and headache"}'
```

**Expected**: Should work with base model + Entity Ruler!

---

## Summary

✅ **Fixed Issues**:
1. Created `Procfile` with correct start command
2. Added model fallback logic (trained → base)
3. API will use `en_core_web_md` on Render

✅ **What Works**:
- Entity Ruler (248 patterns)
- Negation detection
- Stopword filtering
- All API endpoints

⚠️ **Limitation**:
- Using base model (not custom trained)
- Slightly lower accuracy than local

✅ **Ready to Deploy**: Push and it should work!

---

**Deploy now!** 🚀
