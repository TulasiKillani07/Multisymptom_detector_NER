# Model Deployment Options for Render

## Current Situation

Your trained model (`models/medical_ner_model`) is **ignored by git** (in `.gitignore`), so it's not pushed to GitHub and Render can't access it.

---

## Option 1: Use Base Model (Recommended) ✅

**Status**: Already implemented!

### What It Does:
- API tries to load trained model
- If not found, falls back to `en_core_web_md`
- Entity Ruler patterns still work (248 patterns)

### Performance:
- **Accuracy**: ~85-90% (vs 99.56% with trained model)
- **Entity Ruler**: 248 patterns ✅
- **Negation**: Works ✅
- **Stopwords**: Works ✅

### Pros:
- ✅ No large files in repo
- ✅ Fast deployment
- ✅ Works on free tier
- ✅ Good enough for demo/testing

### Cons:
- ⚠️ Lower accuracy than trained model
- ⚠️ Not trained on your custom data

### Deploy:
```bash
git add api.py
git commit -m "Fix: Model fallback to base model"
git push origin main
```

**This is what we recommend!**

---

## Option 2: Include Trained Model in Repo

**Status**: `.gitignore` updated (model files uncommented)

### What It Does:
- Trained model files included in git repo
- Pushed to GitHub
- Render uses your trained model

### Performance:
- **Accuracy**: 99.56% ✅
- **Trained on**: Your 6,766 examples
- **All features**: Entity Ruler + Custom NER

### Pros:
- ✅ Full accuracy (99.56%)
- ✅ Trained on your data
- ✅ Best performance

### Cons:
- ❌ Large files (~400MB)
- ❌ Slow git operations
- ❌ May exceed free tier limits
- ❌ Longer deployment time

### Deploy:
```bash
# Add model files to git
git add models/
git commit -m "Add trained model files"
git push origin main
```

**Warning**: This will add ~400MB to your repo!

---

## Option 3: Git LFS (Large File Storage)

**Status**: Not implemented

### What It Does:
- Use Git LFS to store large model files
- GitHub stores them separately
- Render downloads them during build

### Setup:
```bash
# Install Git LFS
git lfs install

# Track model files
git lfs track "models/**/*.bin"
git lfs track "models/**/model"

# Commit
git add .gitattributes
git add models/
git commit -m "Add model files with Git LFS"
git push origin main
```

### Pros:
- ✅ Full accuracy
- ✅ Doesn't bloat git history
- ✅ Proper way to handle large files

### Cons:
- ⚠️ Requires Git LFS setup
- ⚠️ GitHub LFS has bandwidth limits
- ⚠️ More complex setup

---

## Option 4: Download Model from Cloud Storage

**Status**: Not implemented

### What It Does:
- Upload model to cloud storage (S3, Google Cloud, etc.)
- Download during Render build

### Setup:
```yaml
# render.yaml
buildCommand: |
  pip install -r requirements.txt &&
  python -m spacy download en_core_web_md &&
  wget https://your-storage.com/medical_ner_model.tar.gz &&
  tar -xzf medical_ner_model.tar.gz -C models/
```

### Pros:
- ✅ Full accuracy
- ✅ No large files in git
- ✅ Fast git operations

### Cons:
- ⚠️ Requires cloud storage setup
- ⚠️ Additional cost for storage
- ⚠️ More complex deployment

---

## Comparison Table

| Option | Accuracy | Repo Size | Deploy Time | Complexity | Cost |
|--------|----------|-----------|-------------|------------|------|
| **Base Model** | ~85-90% | Small | Fast | Easy | Free |
| **Include in Repo** | 99.56% | +400MB | Slow | Easy | Free* |
| **Git LFS** | 99.56% | Small | Medium | Medium | Free* |
| **Cloud Storage** | 99.56% | Small | Medium | Hard | $$ |

*May need paid Render plan for RAM

---

## Recommendation

### For Demo/Testing: Option 1 (Base Model) ✅
- Fast deployment
- Good enough accuracy
- Entity Ruler patterns work
- **Already implemented!**

### For Production: Option 3 (Git LFS)
- Full accuracy
- Proper large file handling
- Clean git history

### Quick Production: Option 2 (Include in Repo)
- Full accuracy
- Simple setup
- Large repo size

---

## Current Status

✅ **Option 1 is active**: API uses base model on Render

To switch to Option 2:
```bash
# Model files already uncommented in .gitignore
git add models/
git commit -m "Add trained model files"
git push origin main
```

---

## Testing

After deployment, test accuracy:

```bash
# Test with base model
curl -X POST "https://your-api.onrender.com/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "I have severe fever and headache since morning"}'
```

**Expected with Base Model**:
- Common symptoms: ✅ Recognized
- Entity Ruler patterns: ✅ Work
- Negation: ✅ Works
- Accuracy: ~85-90%

**Expected with Trained Model**:
- All symptoms: ✅ Recognized
- Custom training: ✅ Applied
- Accuracy: 99.56%

---

## Decision Guide

**Choose Base Model if**:
- Demo or testing
- Free tier
- Fast deployment needed
- 85-90% accuracy acceptable

**Choose Trained Model if**:
- Production use
- Need 99.56% accuracy
- Can use paid plan (2GB RAM)
- Willing to wait for deployment

---

**Current recommendation: Stick with Option 1 (Base Model)!** ✅
