---
title: LungScan Backend
emoji: 🫁
colorFrom: blue
colorTo: indigo
sdk: docker
sdk_version: "20.10.17"
app_port: 7860
pinned: false
---

# 🩺 LungScan: Advanced Diagnostic Intelligence

**LungScan** is a high-performance, full-stack medical diagnostic platform designed to assist clinicians in the rapid and explainable interpretation of chest X-rays.

[![Deployed on Vercel](https://img.shields.io/badge/Frontend-Vercel-black?style=for-the-badge&logo=vercel)](https://lungai-v2.vercel.app)
[![Backend on Hugging Face](https://img.shields.io/badge/Backend-Hugging_Face-blue?style=for-the-badge&logo=huggingface)](https://huggingface.co/spaces/mittalyash/lungai-backend)

---

## 🚩 Problem Statement
In modern healthcare, interpreted chest X-rays are often a bottleneck. Clinicians face **diagnostic latency**, a lack of **AI explainability** (black-box predictions), and difficulty in managing **diagnostic history**. **LungScan** addresses these issues by providing a centralized, secure, and mobile-responsive suite that focuses on evidence-based clinician support.

## 💎 Key Features
- **Explainable AI (Grad-CAM)**: Visual heatmaps highlight precisely *where* the model identifies pathology (Pneumonia, TB, COVID-19, or Normal).
- **Professional Clinical Reports**: Automated PDF generation for physical medical records.
- **Clinician Dashboard**: Secure JWT-based history with data isolation—each doctor manages their own audit trail and patient analytics.
- **Ultra-Wide Optimization**: Tailored UI for 16-inch medical monitors with a 9:3 information-to-image ratio.
- **Professional Printing**: Specialized `@media print` rules for standardized diagnostic output.

---

## 🛠️ Technology Stack
- **Frontend**: React 18, Vite, TailwindCSS, Framer Motion (for medical-grade animations).
- **Backend**: FastAPI, PyTorch (ResNet-50 Classifier), Grad-CAM.
- **Security**: JWT Authentication, Bcrypt Hashing, Python-jose.
- **Deployment**: Vercel (Frontend) & Docker on Hugging Face Spaces (Backend).

---

## 🗺️ Project Structure
```bash
├── backend/            # FastAPI Project with ML services
│   ├── models/         # ResNet Classifier & Model Loader
│   ├── services/       # Prediction, Grad-CAM, & Report Services
│   └── routes/         # Authenticated API endpoints
├── frontend/           # Vite + React Application
│   ├── src/components/ # Responsive Diagnostic Components
│   └── src/services/   # API & Authentication Client
└── data/               # Persistent CSV Audit Logs
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/mittalyash616/LungScan.git
cd LungScan
```

### 2. Backend Setup
```bash
# Install dependencies
pip install -r requirements.txt
# Run the API
python -m uvicorn backend.app:lung_api --reload
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 🤝 Hand-off
*Designed for high-performance clinical environments. LungScan is ready for duty.*
