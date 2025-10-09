# 🚀 Quick Deployment Guide

## Step 1: Push to GitHub (2 minutes)

```bash
# Initialize git repository
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Semantic Document Summarizer MVP"

# Add remote (replace with your GitHub repo URL)
git remote add origin https://github.com/Prashant-ambati/stunning-octo-barnacle.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 2: Deploy API to Railway (5 minutes)

1. Go to [Railway.app](https://railway.app)
2. Click "Deploy from GitHub repo"
3. Select your repository
4. Railway will auto-detect Python and deploy `app_simple.py`
5. Copy the deployment URL (e.g., `https://your-app.railway.app`)

## Step 3: Deploy Frontend to Streamlit Cloud (5 minutes)

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "New app"
3. Select your GitHub repository
4. Set main file path: `streamlit_app.py`
5. **Important**: Update the `API_URL` in `streamlit_app.py`:
   ```python
   API_URL = "https://your-app.railway.app"  # Replace with your Railway URL
   ```
6. Deploy the app

## Step 4: Test Everything (2 minutes)

1. Visit your Streamlit app URL
2. Test summarization with sample text
3. Check API documentation at `your-railway-url/docs`

## 🎉 You're Live!

Total time: ~15 minutes for full deployment

### What's Deployed:
- ✅ **API**: Railway hosting the BART summarization service
- ✅ **Frontend**: Streamlit Cloud hosting the web interface
- ✅ **Documentation**: Automatic API docs at `/docs`

### Next Steps:
- Add custom domain (optional)
- Set up monitoring
- Add GitHub Actions CI/CD (later)
- Scale based on usage

## 🔧 Troubleshooting

### API Issues:
- Check Railway logs for model loading errors
- Ensure sufficient memory (1.5GB+ needed)
- Verify Python version compatibility

### Frontend Issues:
- Update `API_URL` in `streamlit_app.py`
- Check CORS settings if needed
- Verify API is responding at `/health`

### Performance:
- First request may be slow (model loading)
- Subsequent requests should be ~10-15 seconds
- Consider upgrading Railway plan for better performance

## 📞 Support

If you encounter issues:
1. Check the logs in Railway dashboard
2. Test API endpoints directly
3. Verify model loading in Railway logs
4. Open GitHub issue if needed