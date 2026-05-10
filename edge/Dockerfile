FROM python:3.11-slim

LABEL maintainer="ihsan.uk1982@gmail.com"
LABEL description="Smart City Edge AI Service"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

COPY requirements-edge.txt .
RUN pip install --no-cache-dir -r requirements-edge.txt

COPY edge/ ./edge/
COPY ai-models/ ./ai-models/

RUN useradd -m -r edgeuser && chown -R edgeuser:edgeuser /app
USER edgeuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD curl -f http://localhost:8000/metrics || exit 1

CMD ["python", "edge/ai_inference.py"]
