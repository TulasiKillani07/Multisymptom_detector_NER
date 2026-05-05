# Render Deployment Guide

## Prerequisites

- ✅ GitHub account
- ✅ Render account (free tier available)
- ✅ Git repository with your code

---

## Files Required for Render ✅

All files are ready:

1. ✅ **`render.yaml`** - Render configuration
2. ✅ **`requirements.txt`** - Python dependencies
3. ✅ **`runtime.txt`** - Python version (3.10.13)
4. ✅ **`api.py`** - FastAPI application (updated for PORT env var)

---

## Deployment Steps

### Step 1: Push Code to GitHub

```bash
# Initialize git (if not already)
git init

# Add files
git add .

# Commit
git commit -m "Prepare for Render deployment"

# Add remote (replace with your repo URL)
git remote add origin https://github.com/yourusername/medical-ner-api.git

# Push
git push -u origin main
```

### Step 2: Connect to Render

1. Go to [Render Dashboard](https://dashboard.render.com/)
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Select your repository

### Step 3: Configure Service

Render will auto-detect `render.yaml`, but verify:

**Basic Settings:**
- **Name**: `medical-ner-api`
- **Region**: Oregon (or closest to you)
- **Branch**: `main`
- **Runtime**: Python 3

**Build & Deploy:**
- **Build Command**: 
  ```bash
  pip install -r requirements.txt && python -m spacy download en_core_web_md
  ```
- **Start Command**: 
  ```bash
  uvicorn api:app --host 0.0.0.0 --port $PORT
  ```

**Environment Variables:**
- `PYTHON_VERSION`: `3.10.13`
- `PORT`: (auto-set by Render)

**Plan:**
- Free tier (512MB RAM, shared CPU)

### Step 4: Deploy

1. Click **"Create Web Service"**
2. Wait for build (5-10 minutes first time)
3. Watch logs for progress

---

## Build Process

Render will:
1. ✅ Clone your repository
2. ✅ Install Python 3.10.13
3. ✅ Install dependencies from `requirements.txt`
4. ✅ Download spaCy model (`en_core_web_md`)
5. ✅ Start uvicorn server

---

## Expected Build Logs

```
==> Cloning from https://github.com/yourusername/medical-ner-api...
==> Using Python version 3.10.13
==> Installing dependencies from requirements.txt
==> Downloading spaCy model: en_core_web_md
✅ Download and installation successful
==> Starting service with 'uvicorn api:app --host 0.0.0.0 --port $PORT'
🔄 Loading spaCy model...
✅ Model loaded successfully
✅ Entity Ruler added with 248 patterns
📋 Pipeline: ['sentencizer', 'entity_ruler', 'ner']
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:10000
==> Your service is live 🎉
```

---

## Access Your API

After deployment, Render provides a URL:

**Your API URL**: `https://medical-ner-api-xxxx.onrender.com`

**Endpoints:**
- **Root**: `https://medical-ner-api-xxxx.onrender.com/`
- **Health**: `https://medical-ner-api-xxxx.onrender.com/health`
- **Predict**: `https://medical-ner-api-xxxx.onrender.com/predict`
- **Batch Predict**: `https://medical-ner-api-xxxx.onrender.com/batch-predict`
- **Swagger Docs**: `https://medical-ner-api-xxxx.onrender.com/docs`

---

## Test Your Deployed API

### Using curl:
```bash
curl -X POST "https://medical-ner-api-xxxx.onrender.com/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "I have fever and headache"}'
```

### Using Python:
```python
import requests

url = "https://medical-ner-api-xxxx.onrender.com/predict"
data = {"text": "I have fever and headache"}

response = requests.post(url, json=data)
print(response.json())
```

### Using Swagger UI:
Visit: `https://medical-ner-api-xxxx.onrender.com/docs`

---

## Important Notes

### 1. Free Tier Limitations
- **RAM**: 512MB (may be tight for spaCy model)
- **CPU**: Shared
- **Sleep**: Spins down after 15 min inactivity
- **Cold Start**: 30-60 seconds to wake up

### 2. Model Size
- spaCy model (`en_core_web_md`): ~400MB
- May need to upgrade to paid plan if OOM errors occur

### 3. Cold Starts
First request after sleep will be slow:
- Model loading: ~2-3 seconds
- Total cold start: ~30-60 seconds

### 4. Persistent Storage
Render free tier has **no persistent storage**:
- Model is downloaded on each deploy
- No file uploads persist

---

## Troubleshooting

### Build Fails: "Out of Memory"
**Problem**: Model too large for free tier

**Solution**: Upgrade to Starter plan ($7/month, 512MB → 2GB RAM)

### Build Fails: "spaCy model not found"
**Problem**: Model download failed

**Solution**: Check build command includes:
```bash
python -m spacy download en_core_web_md
```

### Service Crashes: "Application startup failed"
**Problem**: Model loading error

**Solution**: Check logs for specific error:
```bash
render logs --tail
```

### Slow Response Times
**Problem**: Cold start after sleep

**Solutions**:
1. Keep service awake with cron job (ping every 10 min)
2. Upgrade to paid plan (no sleep)

### Port Binding Error
**Problem**: Not using `$PORT` environment variable

**Solution**: Ensure start command uses `$PORT`:
```bash
uvicorn api:app --host 0.0.0.0 --port $PORT
```

---

## Monitoring

### View Logs
```bash
# Install Render CLI
npm install -g render-cli

# Login
render login

# View logs
render logs --tail
```

### Health Check
```bash
curl https://medical-ner-api-xxxx.onrender.com/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "pipeline": ["sentencizer", "entity_ruler", "ner"]
}
```

---

## Updating Your Deployment

### Method 1: Git Push (Automatic)
```bash
# Make changes
git add .
git commit -m "Update API"
git push

# Render auto-deploys on push
```

### Method 2: Manual Deploy
1. Go to Render Dashboard
2. Select your service
3. Click "Manual Deploy" → "Deploy latest commit"

---

## Environment Variables (Optional)

Add in Render Dashboard → Environment:

```
PYTHON_VERSION=3.10.13
LOG_LEVEL=info
MAX_WORKERS=1
```

---

## Upgrade to Paid Plan (If Needed)

**Starter Plan ($7/month):**
- 2GB RAM ✅ (enough for spaCy model)
- No sleep ✅
- Faster CPU
- Custom domain

**Recommended if:**
- Free tier runs out of memory
- Need faster response times
- Production use

---

## Custom Domain (Optional)

1. Go to service settings
2. Add custom domain
3. Update DNS records:
   ```
   CNAME: api.yourdomain.com → medical-ner-api-xxxx.onrender.com
   ```

---

## Security (Production)

### Add API Key Authentication:
```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = os.getenv("API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key")

@app.post("/predict")
async def predict(request: PredictionRequest, api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    # ... rest of code
```

Add `API_KEY` environment variable in Render.

---

## Cost Estimate

**Free Tier:**
- Cost: $0/month
- RAM: 512MB
- Sleeps after 15 min

**Starter Plan:**
- Cost: $7/month
- RAM: 2GB ✅ (recommended)
- No sleep

**Standard Plan:**
- Cost: $25/month
- RAM: 4GB
- Faster CPU

---

## Checklist

Before deploying:
- [ ] `render.yaml` exists
- [ ] `requirements.txt` updated
- [ ] `runtime.txt` has Python version
- [ ] `api.py` uses `PORT` env var
- [ ] Code pushed to GitHub
- [ ] GitHub repo connected to Render
- [ ] Build command includes spaCy model download
- [ ] Start command uses uvicorn

---

## Support

- **Render Docs**: https://render.com/docs
- **Render Community**: https://community.render.com/
- **Status**: https://status.render.com/

---

**Your API is ready to deploy!** 🚀
