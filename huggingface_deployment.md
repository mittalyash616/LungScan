# Hugging Face Spaces Deployment Guide

Hugging Face Spaces allows you to deploy heavy ML models for free using their Docker environment. We have already prepared your `Dockerfile` and codebase for this transition.

Follow these exact steps to deploy the FastAPI backend:

### 1. Create a New Hugging Face Space
1. Go to [huggingface.co/spaces](https://huggingface.co/spaces) and click **Create new Space**.
2. **Space Name**: Name it something like `lungai-backend`.
3. **Select the Space SDK**: Click **Docker** (Blank).
4. Click **Create Space**.

### 2. Upload Your Codebase (Hybrid Strategy)

> [!IMPORTANT]
> **CRITICAL ORDER**: You must push the code via terminal **BEFORE** uploading the large model file via the website. If you push code later, it will delete your uploaded model.

#### Step A: Clean Start for Code (DO THIS FIRST)
Run these commands to start fresh and push ONLY the code files:

```bash
# 1. Start fresh
rm -rf .git
git init
git remote add origin https://huggingface.co/spaces/Mittalyash/lungai-backend

# 2. Add all code, config, and the mandatory README
git add Dockerfile .dockerignore requirements.txt prediction_audit_log.csv README.md backend/ training/
git commit -m "Deploying backend with mandatory README"

# 3. Force push the clean code
git push -f origin main
```

#### Step B: Upload the Large Model via Web Interface (DO THIS SECOND)
Now that the code and README are pushed, upload your 98MB model:
1. In your Hugging Face Space, go to the **Files and versions** tab.
2. Click **Add File** -> **Upload files**.
3. Drag and drop `model.pt` from your computer and click **Commit to main**. 
4. Hugging Face will automatically handle the LFS conversion and start the build.

> **🔐 Authentication Note:**
> When prompted for a password during `git push`, use your **User Access Token** (with Write role) instead of your password.

### 3. Build & Deploy
Once your files are pushed, Hugging Face will automatically detect the `Dockerfile` and begin building your container. 
1. Watch the **Logs** tab in Hugging Face.
2. The container builds with an optimized PyTorch CPU backend to save space.
3. It will automatically expose port `7860`.

### 4. Connect to Vercel Frontend
When the build says **Running**, copy the direct URL of your space (e.g., `https://yourusername-lungai-backend.hf.space`).

1. Copy this URL.
2. In your Vercel project dashboard, go to **Settings > Environment Variables**.
3. Add a new variable:
   - **Key**: `VITE_API_URL`
   - **Value**: `https://yourusername-lungai-backend.hf.space` (Ensure there is NO trailing slash `/`).
4. Trigger a new deployment on Vercel or run `npm run build` locally!
