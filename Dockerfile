# 1. Base Image
FROM python:3.10-slim

# 2. System Dependencies
# OpenCV requires glib and libGL
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 3. Working Directory
WORKDIR /app

# 4. Install PyTorch (CPU-only version to save >1.5GB of space)
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

# 5. Install other Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy Application Source Code
COPY backend/ ./backend/
COPY training/ ./training/

# 7. Copy Data & Machine Learning Components
COPY model.pt .
COPY prediction_audit_log.csv .

# 8. Create necessary artifact output directories with open permissions
RUN mkdir -p heatmaps reports \
    && chmod -R 777 heatmaps reports \
    && chmod 666 prediction_audit_log.csv

# 9. Hugging Face Spaces Configuration
# Hugging Face Spaces uses the PORT environment variable (default 7860)
ENV PORT=7860
EXPOSE $PORT

# 10. Start the FastAPI Server
CMD uvicorn backend.app:lung_api --host 0.0.0.0 --port $PORT
