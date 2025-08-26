# 🚀 Deployment Guide

## Deploy to GitHub and Streamlit Cloud

### Step 1: Push to GitHub

```bash
# Initialize git repository (if not already done)
git init

# Add all files
git add .

# Commit files
git commit -m "Initial commit: AI-Powered Job Application Assistant"

# Add your GitHub repository as remote
git remote add origin https://github.com/Karthikeyan260/AI-Powered-Job-Application-Assistant.git

# Push to GitHub
git push -u origin main
```

### Step 2: Deploy to Streamlit Cloud

1. **Go to [share.streamlit.io](https://share.streamlit.io)**

2. **Sign in with GitHub**

3. **Click "New app"**

4. **Fill in the deployment details:**
   - **Repository**: `Karthikeyan260/AI-Powered-Job-Application-Assistant`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: Choose a custom name like `ai-job-assistant` or let Streamlit auto-generate

5. **Click "Deploy!"**

6. **Wait for deployment** (usually takes 2-3 minutes)

### Step 3: Configure API Key in Streamlit Cloud

1. **After deployment, go to your app dashboard**

2. **Click the hamburger menu (⋮) → "Settings"**

3. **Go to "Secrets" tab**

4. **Add your secrets:**
```toml
[general]
GEMINI_API_KEY = "your_actual_gemini_api_key_here"
```

5. **Click "Save"**

6. **Your app will automatically restart with the secrets**

### Step 4: Test Your Deployed App

1. **Visit your app URL** (something like `https://ai-job-assistant.streamlit.app`)

2. **Verify the API key is working** (should show "✅ API Key loaded from secrets!")

3. **Test the main features:**
   - Profile setup
   - Job analysis
   - Cover letter generation

## Environment Variables Reference

### For Local Development (.env file):
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

### For Streamlit Cloud (Secrets):
```toml
[general]
GEMINI_API_KEY = "your_gemini_api_key_here"
```

## Troubleshooting Deployment

### Common Issues:

1. **"Module not found" errors**
   - Check that all dependencies are in `requirements.txt`
   - Ensure package versions are compatible

2. **API key not working**
   - Verify the key is correctly added to Streamlit secrets
   - Check that the key has proper permissions in Google AI Studio

3. **App won't start**
   - Check the logs in Streamlit Cloud dashboard
   - Ensure `app.py` is the correct entry point

4. **Import errors**
   - Make sure all imports are available in the cloud environment
   - Check for any local-only dependencies

### Performance Optimization:

1. **Use specific package versions** in requirements.txt
2. **Minimize dependencies** to reduce build time
3. **Use st.cache** for expensive operations
4. **Optimize file sizes** and data processing

## GitHub Repository Setup

### Recommended branch structure:
- `main` - Production-ready code
- `develop` - Development branch
- `feature/*` - Feature branches

### GitHub Actions (Optional):
You can add CI/CD with GitHub Actions for automated testing and deployment.

### Security:
- Never commit API keys or secrets to the repository
- Use `.gitignore` to exclude sensitive files
- Keep user data out of version control

---

**🎉 Your AI Job Application Assistant is now live and ready to help job seekers worldwide!**
