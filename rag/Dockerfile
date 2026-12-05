FROM python:3.11-slim

# Embeddings pull torch. Set --build-arg INSTALL_EMBEDDINGS=false for a small
# dev-only image (then set EMBEDDING_PROVIDER=hashing + ALLOW_DEV_EMBEDDINGS=true).
ARG INSTALL_EMBEDDINGS=true

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    HF_HOME=/home/appuser/.cache/huggingface

COPY rag/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY rag/requirements-embeddings.txt ./
RUN if [ "$INSTALL_EMBEDDINGS" = "true" ]; then \
        pip install --no-cache-dir torch==2.4.1 --index-url https://download.pytorch.org/whl/cpu && \
        pip install --no-cache-dir -r requirements-embeddings.txt; \
    fi

COPY rag/ ./rag/
COPY scripts/ ./scripts/
COPY ml/explainability/ ./ml/explainability/
COPY ml/__init__.py ./ml/__init__.py
COPY feature_engineering/feature_schema.py ./feature_engineering/feature_schema.py
COPY feature_engineering/__init__.py ./feature_engineering/__init__.py

RUN mkdir -p /app/data/vector_store && \
    useradd -m appuser && \
    chown -R appuser /app
USER appuser

EXPOSE 8002
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8002/health', timeout=4)"
CMD ["sh", "-c", "uvicorn rag.app:app --host 0.0.0.0 --port ${RAG_PORT:-8002}"]
