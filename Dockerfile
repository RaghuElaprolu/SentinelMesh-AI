FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY sentinelmesh ./sentinelmesh
RUN pip install --no-cache-dir .
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "sentinelmesh.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
