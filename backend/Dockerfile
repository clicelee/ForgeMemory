FROM python:3.10-slim

# LIGHT_SERVER=true leaves out speech recognition and watsonx.ai, for servers with about 512 MB of memory
ARG LIGHT_SERVER=false
ENV LIGHT_SERVER=$LIGHT_SERVER

WORKDIR /app

# Install system dependencies for audio
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from their respective directories
COPY backend/requirements.txt ./backend_reqs.txt
COPY ai/requirements.txt ./ai_reqs.txt
COPY ai/requirements-full.txt ./ai_full_reqs.txt

# Upgrade pip and install build tools (librosa 0.10.1 needs pkg_resources, which newer setuptools removed)
RUN pip install --no-cache-dir --upgrade pip "setuptools<81" wheel

# Install dependencies
RUN pip install --no-cache-dir -r backend_reqs.txt -r ai_reqs.txt

# Install CPU-only Torch first (to avoid massive GPU libs)
RUN if [ "$LIGHT_SERVER" != "true" ]; then \
        pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && \
        pip install --no-cache-dir -r ai_full_reqs.txt; \
    fi

# Copy source code - using specific paths
COPY backend/ /app/
COPY ai/ /app/ai/

# Compile the sound analysis now, which takes minutes on a small server.
# The generic CPU name keeps the result valid on other machines.
ENV NUMBA_CPU_NAME=generic
RUN python -c "from ai.utils.audio_processor import audio_processor as a; assert a.extract_features('static/audio/normal_motor.wav') is not None"

# Create data directories
RUN mkdir -p /data/chromadb

# Used unless the environment names another database
ENV DATABASE_URL=sqlite:////data/forgememory.db

EXPOSE 8000

# Hosting services such as Render set PORT
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
