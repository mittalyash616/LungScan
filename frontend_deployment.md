# Vercel Frontend Deployment Guide

Since your React frontend is located in the `frontend/` directory, follow these steps to deploy it to Vercel:

### 1. Install Vercel CLI (If not already installed)
Run this command in your terminal:
```bash
npm install -g vercel
```

### 2. Deploy from the Terminal
Move into your frontend folder and start the deployment:
```bash
cd frontend
vercel
```

### 3. Respond to the Prompts
During the `vercel` command, answer these questions:
1.  **Set up and deploy?** [Y]
2.  **Which scope?** [Select your username]
3.  **Link to existing project?** [N] (Since this is a new deployment)
4.  **What’s your project’s name?** [lungai-v2]
5.  **In which directory is your code located?** `./` (Press enter)
6.  **Want to modify any settings?** [N] (Press enter)

### 4. CRITICAL: Add the Backend URL
Once the deployment finishes (it will say "Preview: [some URL]"), you **MUST** tell Vercel where the AI backend is.

1.  Go to your project on [vercel.com](https://vercel.com/dashboard).
2.  Go to **Settings** -> **Environment Variables**.
3.  Add a new variable:
    - **Key**: `VITE_API_URL`
    - **Value**: `https://mittalyash-lungai-backend.hf.space` (Ensue NO trailing slash `/`).
4.  **Redeploy**: Go to the **Deployments** tab, click the three dots `...` on your latest deployment, and select **Redeploy**.

### 5. Final Verification
Visit your new Vercel URL! 
- Try uploading an image. 
- Try clicking the **"Analytics"** tab.
- Try downloading a **PDF Report** with clinical notes.

**You are now officially LIVE!** 🚀
