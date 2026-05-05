# Render Manual Configuration Guide

## Problem

Render is using wrong start command: `uvicorn app:app` instead of `uvicorn api:app`

This happens when Render's auto-detection overrides `render.yaml` and `Procfile`.

---

## Solution: Manual Configuration

### Step 1: Go to Render Dashboard

1. Go to https://dashboard.render.com/
2. Select your service: `medical-ner-api`
3. Click **"Settings"** tab

### Step 2: Update Start Command

Scroll to **"Build & Deploy"** section:

**Start Command** (change from):
```
uvicorn app:app --host 0.0.0.0 --port 10000
```

**To**:
```
uvicorn api:app --host 0.0.0.0 --port $PORT
```

Click **"Save Changes"**

### Step 3: Update Build Command

**Build Command** (should be):
```
pip install -r requirements.txt && python -m spacy download en_core_web_md
```

If it says something else, update it.

### Step 4: Manual Deploy

1. Click **"Manual Deploy"** button
2. Select **"Deploy latest commit"**
3. Wait for build (~5 minutes)

---

## Expected Build Log

```
==> Installing dependencies
✅ Successfully installed spacy, fastapi, uvicorn, etc.

==> Downloading spaCy model
✅ Successfully installed en_core_web_md-3.8.0

==> Starting service with 'uvicorn api:app --host 0.0.0.0 --port $PORT'
🔄 Loading spaCy model...
✅ Loaded base model: en_core_web_md
✅ Entity Ruler added with 248 patterns
INFO: Uvicorn running on http://0.0.0.0:10000

==> Your service is live 🎉
```

---

## Alternative: Delete and Recreate Service

If manual config doesn't work:

### Step 1: Delete Current Service
1. Go to service settings
2. Scroll to bottom
3. Click **"Delete Web Service"**
4. Confirm deletion

### Step 2: Create New Service
1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repo
3. **IMPORTANT**: In the configuration screen:
   - **Name**: `medical-ner-api`
   - **Build Command**: `pip install -r requirements.txt && python -m spacy download en_core_web_md`
   - **Start Command**: `uvicorn api:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free
4. Click **"Create Web Service"**

---

## Verify Configuration

After deployment, check:

### 1. Health Check
```bash
curl https://your-api.onrender.com/health
```

**Expected**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "pipeline": ["sentencizer", "entity_ruler", "ner"]
}
```

### 2. Test Prediction
```bash
curl -X POST "https://your-api.onrender.com/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "I have fever and headache"}'
```

**Expected**:
```json
{
  "text": "I have fever and headache",
  "entities": [
    {"text": "fever", "label": "SYMPTOM", "start": 7, "end": 12},
    {"text": "headache", "label": "SYMPTOM", "start": 17, "end": 25}
  ],
  "entity_count": 2
}
```

---

## Why This Happens

Render's auto-detection looks for common patterns:
- If it finds `app.py` → uses `uvicorn app:app`
- If it finds `main.py` → uses `uvicorn main:app`
- If it finds `api.py` → **should** use `uvicorn api:app` (but sometimes doesn't)

**Solution**: Manual configuration overrides auto-detection.

---

## Screenshot Guide

### Where to Find Settings

```
Dashboard → Your Service → Settings Tab
↓
Build & Deploy Section
↓
Start Command: [Edit here]
Build Command: [Edit here]
↓
Save Changes → Manual Deploy
```

---

## Common Mistakes

❌ **Wrong**: `uvicorn app:app`
✅ **Correct**: `uvicorn api:app`

❌ **Wrong**: `python -m spacy download en_core_web_sm`
✅ **Correct**: `python -m spacy download en_core_web_md`

❌ **Wrong**: `--port 10000`
✅ **Correct**: `--port $PORT` (use environment variable)

---

## If Still Not Working

### Check Logs
1. Go to service dashboard
2. Click **"Logs"** tab
3. Look for error messages

### Common Errors

**Error**: `Could not import module "app"`
**Fix**: Change start command to `uvicorn api:app`

**Error**: `Model not found: en_core_web_md`
**Fix**: Add to build command: `python -m spacy download en_core_web_md`

**Error**: `Port already in use`
**Fix**: Use `$PORT` instead of hardcoded port

---

## Contact Support

If nothing works:
1. Go to https://render.com/docs/troubleshooting-deploys
2. Or contact Render support with:
   - Service name: `medical-ner-api`
   - Error: "Start command using wrong module name"
   - Expected: `uvicorn api:app`
   - Actual: `uvicorn app:app`

---

**Manual configuration should fix it!** 🚀
