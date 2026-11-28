# ============================================================
#  Multi-stage Dockerfile – Riesgo Crediticio
#  Targets: api  (FastAPI + modelo)
#           agent (Gradio + ollama_service)
# ============================================================

# ---- imagen base compartida ----
FROM python:3.11-slim AS base
WORKDIR /app

# ---- API (FastAPI) ----
FROM base AS api
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api/ .
COPY models/ models/
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]

# ---- Agente (Gradio) ----
FROM base AS agent
COPY agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent/ .
EXPOSE 7860
CMD ["python", "app.py"]
