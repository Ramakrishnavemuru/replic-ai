FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.container.lock /app/backend/requirements.container.lock
# Fetch only the pinned CPU wheel from the PyTorch repository.
RUN pip install --no-cache-dir --no-deps --index-url https://download.pytorch.org/whl/cpu "$(grep '^torch==.*+cpu' backend/requirements.container.lock | cut -d ' ' -f 1)" && pip install --no-cache-dir -r backend/requirements.container.lock && pip check
COPY alembic.ini /app/alembic.ini
COPY backend /app/backend
COPY sample-data/synthetic_iris_claim.pdf /app/sample-data/synthetic_iris_claim.pdf
RUN useradd --create-home lab && mkdir -p /app/data /app/stores && chown lab /app/data /app/stores
USER lab
ENV DATABASE_URL=sqlite:////app/data/replicai.db STORAGE_ROOT=/app/data/storage
EXPOSE 8000
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
