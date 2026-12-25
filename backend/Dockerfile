FROM python:3.10-slim

WORKDIR /app

# Install system dependencies for audio and database
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from their respective directories
COPY backend/requirements.txt ./backend_reqs.txt
COPY ai/requirements.txt ./ai_reqs.txt

# Upgrade pip and install build tools (librosa 0.10.1 needs pkg_resources, which newer setuptools removed)
RUN pip install --no-cache-dir --upgrade pip "setuptools<81" wheel

# Install CPU-only Torch first (to avoid massive GPU libs)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Install dependencies
RUN pip install --no-cache-dir -r backend_reqs.txt
RUN pip install --no-cache-dir -r ai_reqs.txt

# Copy source code - using specific paths
COPY backend/ /app/
COPY ai/ /app/ai/

# Create data directories
RUN mkdir -p /data/chromadb

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
