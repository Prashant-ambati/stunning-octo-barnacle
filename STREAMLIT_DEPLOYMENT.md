# 🚀 Streamlit Cloud Deployment Guide

## Step-by-Step Deployment Instructions

### 1. Deploy API Backend (Railway - Recommended)

#### Option A: Railway (Free Tier Available)
1. Go to [Railway](https://railway.app)
2. Sign up/Login with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select `Prashant-ambati/stunning-octo-barnacle`
5. Railway will auto-detect the Python app
6. Add these environment variables:
   ```
   PORT=8000
   MODEL_NAME=facebook/bart-large-cnn
   ```
7. In the settings, set:
   - **Start Command**: `python api_cloud.py`
   - **Root Directory**: `/` (leave empty)
8. Deploy and note your API URL (e.g., `https://your-app.railway.app`)

#### Option B: Render (Free Tier Available)
1. Go to [Render](https://render.com)
2. Sign up/Login with GitHub
3. Click "New" → "Web Service"
4. Connect `Prashant-ambati/stunning-octo-barnacle`
5. Configure:
   - **Name**: `semantic-summarizer-api`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements_cloud.txt`
   - **Start Command**: `python api_cloud.py`
6. Add environment variables:
   ```
   PORT=10000
   MODEL_NAME=facebook/bart-large-cnn
   ```
7. Deploy and note your API URL

### 2. Deploy Streamlit Frontend

#### Streamlit Cloud (Free)
1. Go to [Streamlit Cloud](https://share.streamlit.io)
2. Sign up/Login with GitHub
3. Click "New app"
4. Select:
   - **Repository**: `Prashant-ambati/stunning-octo-barnacle`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
5. Click "Advanced settings" and add:
   ```
   API_URL=https://your-railway-or-render-url.com
   ```
   (Replace with your actual API URL from step 1)
6. Click "Deploy"
7. Your Streamlit app will be available at: `https://your-app-name.streamlit.app`

### 3. Test Your Deployment

1. **Test API Health**:
   ```bash
   curl https://your-api-url.com/health
   ```

2. **Test Summarization**:
   ```bash
   curl -X POST "https://your-api-url.com/summarize" \
     -H "Content-Type: application/json" \
     -d '{
       "text": "Your test text here...",
       "max_length": 150,
       "min_length": 50
     }'
   ```

3. **Test Frontend**: Visit your Streamlit app URL and try summarizing text

## 🔧 Configuration Options

### Environment Variables for API

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `8000` | Port for the API server |
| `MODEL_NAME` | `facebook/bart-large-cnn` | HuggingFace model name |

### Environment Variables for Streamlit

| Variable | Default | Description |
|----------|---------|-------------|
| `API_URL` | `http://localhost:8002` | URL of your deployed API |

## 🚨 Troubleshooting

### Common Issues

1. **Model Loading Timeout**:
   - The BART model is large (~1.6GB)
   - First deployment may take 5-10 minutes
   - Check deployment logs for progress

2. **Memory Issues**:
   - BART-large requires ~2GB RAM
   - Use free tiers with sufficient memory
   - Consider using `facebook/bart-base` for smaller memory footprint

3. **API Connection Issues**:
   - Ensure API URL in Streamlit app is correct
   - Check CORS settings in API
   - Verify API is responding to health checks

4. **Slow Inference**:
   - First request may be slow (model loading)
   - Subsequent requests should be faster
   - Consider using smaller model for faster inference

### Performance Optimization

1. **For API**:
   - Use `num_beams=2` instead of 4 for faster inference
   - Enable model caching
   - Consider using ONNX optimization

2. **For Streamlit**:
   - Add loading indicators
   - Cache API responses
   - Implement request timeout handling

## 📊 Expected Performance

- **Model Loading**: 2-5 minutes (first deployment)
- **API Response**: 10-30 seconds per summary
- **Memory Usage**: ~2GB for API, ~500MB for Streamlit
- **Compression Ratio**: 2-5x typical reduction

## 🎯 Next Steps

1. **Custom Domain**: Configure custom domains in platform settings
2. **Monitoring**: Set up health checks and monitoring
3. **Scaling**: Upgrade to paid tiers for better performance
4. **Features**: Add user authentication, summary history, etc.

## 📞 Support

If you encounter issues:
1. Check deployment logs in your platform dashboard
2. Test API endpoints manually
3. Verify environment variables are set correctly
4. Open an issue in the GitHub repository

---

🎉 **Congratulations!** Your Semantic Document Summarizer is now live on the web!