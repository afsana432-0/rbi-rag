FROM python:3.13-slim
WORKDIR /app
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r requirements-api.txt
COPY . .
ENV FASTEMBED_CACHE_PATH=/app/models
RUN python -c "import rag; rag.load()"
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
