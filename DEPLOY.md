# Deployment Guide - Render

This guide walks through deploying the Disease Prediction API to [Render](https://render.com).

## Prerequisites

1. GitHub repository with the project code
2. Render account (free tier available at render.com)
3. Pre-trained models in `saved_model/` folder (already included)

## Step-by-Step Deployment

### 1. Push to GitHub

Ensure your code is pushed to a GitHub repository:

```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

### 2. Create a Render Web Service

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New Web Service"** 
3. Connect your GitHub repository and select this project
4. Configure:
   - **Name**: `disease-prediction` (or your choice)
   - **Environment**: `Python`
   - **Region**: Choose closest to your users
   - **Plan**: `Free` (or Pro for production)
   - **Build Command**: Leave blank (uses Procfile)
   - **Start Command**: Leave blank (uses Procfile)

### 3. Set Environment Variables (Optional)

If using environment-specific settings, add in the Render dashboard:
- No special variables needed for this project (uses defaults from `config.yaml`)

### 4. Deploy

Click **"Create Web Service"**. Render will:
1. Clone your repo
2. Install dependencies from `requirements.txt`
3. Start the service using `gunicorn` via `Procfile`

Deployment takes ~2-3 minutes. You'll see a live URL: `https://disease-prediction.onrender.com`

## API Usage

Once deployed, interact with the API:

### Health Check
```bash
curl https://disease-prediction.onrender.com/health
```
Response: `{"status":"ok"}`

### Prediction

**Request (list format)**:
```bash
curl -X POST https://disease-prediction.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{"symptoms": ["itching", "red_sore_around_nose"]}'
```

**Request (dict format)**:
```bash
curl -X POST https://disease-prediction.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{"symptoms": {"itching": 1, "red_sore_around_nose": 1}}'
```

**Response**:
```json
{"prediction": "Impetigo"}
```

## Troubleshooting

### Model not available
- Ensure `saved_model/` folder is committed to git
- Check Render logs for errors: Dashboard → Logs tab
- Verify all model files exist with correct names

### 502 Bad Gateway
- Check if the app is running: Dashboard → Logs
- Ensure no port conflicts with `Procfile`

### Dependency installation fails
- CI may take longer for `scikit-learn` (normal, takes 1-3 min)
- Check Logs tab for build progress

## Files Explained

- **`app.py`**: Flask API server
- **`Procfile`**: Instructions for Render to start gunicorn
- **`render.yaml`**: Optional declarative config for Render (auto-detected)
- **`requirements.txt`**: Python dependencies
- **`config.yaml`**: Model and dataset paths
- **`saved_model/`**: Pre-trained ML models (Random Forest, Decision Tree, etc.)

## Post-Deployment

- Monitor Render dashboard for errors
- Test the `/health` and `/predict` endpoints regularly
- For updates, push to GitHub and Render will auto-redeploy (if auto-deploy enabled)

---

**Note**: Free-tier Render services spin down after 15 min of inactivity. Upgrade to Pro for always-on service.
