
# Base Python image
FROM python:3.13-slim

# Application working directory
WORKDIR /app

# Python environment configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install required system libraries
RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency configuration
COPY requirements.txt .

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip

# Install CPU-only PyTorch
RUN pip install --no-cache-dir torch==2.14.1 \
    --index-url https://download.pytorch.org/whl/cpu

# Install application dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download and save the embedding model locally
RUN python -c "from sentence_transformers import SentenceTransformer; model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu'); model.save_pretrained('/opt/embedding_model')"

# Configure offline mock mode
ENV MOCK_LLM=1
ENV EMBEDDING_MODEL=/opt/embedding_model
ENV HF_HUB_OFFLINE=1
ENV TRANSFORMERS_OFFLINE=1
ENV ANONYMIZED_TELEMETRY=False

# Copy application and policy documents
COPY main.py .
COPY docs/ ./docs/

# Expose API port
EXPOSE 7860

# Launch FastAPI using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
