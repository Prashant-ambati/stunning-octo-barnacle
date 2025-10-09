# 🚂 Railway API Deployment Guide

## Quick Railway Deployment (5 minutes)

### 1. **Go to Railway** (1 minute)
- Visit: [https://railway.app](https://railway.app)
- Click **"Login"** with GitHub
- Authorize Railway to access your repositories

### 2. **Deploy from GitHub** (2 minutes)
- Click **"Deploy from GitHub repo"**
- Select `Prashant-ambati/stunning-octo-barnacle`
- Railway will automatically detect it's a Python project
- Click **"Deploy Now"**

### 3. **Configure Settings** (1 minute)
- Railway auto-detects `app_simple.py` as the main file
- **Start Command**: `python app_simple.py` (auto-detected)
- **Port**: `8002` (configured in code)
- **Build Command**: `pip install -r requirements_api.txt` (auto-detected)

### 4. **Wait for Deployment** (2-5 minutes)
- Railway will:
  - Install Python dependencies
  - Download BART model (~1.6GB)
  - Start the API server
- Check logs for "✅ Model loaded successfully!"

### 5. **Get Your API URL**
- Once deployed, Railway provides a URL like:
  - `https://stunning-octo-barnacle-production.up.railway.app`
- Copy this URL for Streamlit configuration

## 🔧 **Railway Configuration**

### **Automatic Detection**
Railway automatically detects:
- ✅ **Language**: Python 3.11
- ✅ **Dependencies**: `requirements_api.txt`
- ✅ **Start Command**: `python app_simple.py`
- ✅ **Port**: 8002 (from code)

### **Environment Variables** (Optional)
You can set these in Railway dashboard:
```bash
PORT=8002
PYTHONUNBUFFERED=1
```

### **Resource Requirements**
- **Memory**: ~2GB (for BART model)
- **CPU**: 1 vCPU minimum
- **Storage**: ~3GB (for model cache)

## 📊 **Monitoring Your API**

### **Health Check**
- Visit: `https://your-app.railway.app/health`
- Should return: `{"status":"healthy","model_loaded":true,"device":"cpu"}`

### **API Documentation**
- Visit: `https://your-app.railway.app/docs`
- Interactive Swagger UI for testing endpoints

### **Test Endpoint**
```bash
curl -X POST "https://your-app.railway.app/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Your long text here...",
    "max_length": 150,
    "min_length": 50
  }'
```

## 🐛 **Troubleshooting**

### **Common Issues**

#### 1. **Build Fails**
- **Check**: `requirements_api.txt` has correct dependencies
- **Solution**: Verify all packages are available on PyPI

#### 2. **Model Loading Timeout**
- **Cause**: BART model download takes time
- **Solution**: Wait 5-10 minutes for first deployment

#### 3. **Memory Issues**
- **Cause**: BART model needs ~1.5GB RAM
- **Solution**: Upgrade Railway plan if needed

#### 4. **Port Issues**
- **Cause**: Railway expects app to bind to `$PORT`
- **Solution**: Code already handles this correctly

### **Checking Logs**
1. Go to Railway dashboard
2. Click on your project
3. Click "View Logs"
4. Look for:
   - `🚀 Loading BART model...`
   - `✅ Model loaded successfully on cpu!`
   - `INFO: Application startup complete.`

## 💰 **Railway Pricing**

- **Free Tier**: $5 credit monthly
- **Usage**: ~$0.10-0.20 per hour for this app
- **Estimate**: Can run ~25-50 hours/month free
- **Upgrade**: $5/month for more resources

## 🔗 **Next Steps**

1. **Copy your Railway URL**
2. **Update Streamlit app**:
   ```python
   API_URL = "https://your-app.railway.app"
   ```
3. **Commit and push changes**
4. **Deploy Streamlit app**

## 🎯 **Success Indicators**

Your API is ready when:
- ✅ Railway shows "Deployed" status
- ✅ Health check returns 200 OK
- ✅ `/docs` endpoint loads Swagger UI
- ✅ Test summarization request works
- ✅ Logs show "Model loaded successfully"

## 🚀 **Your API is Live!**

Once deployed, your API will be:
- ✅ **Publicly accessible** with HTTPS
- ✅ **Auto-scaling** based on traffic
- ✅ **Monitored** with Railway dashboard
- ✅ **Updated** automatically on git push

Ready to connect to your Streamlit frontend! 🎉