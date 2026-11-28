FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY data/documents ./data/documents
# Utilisateur sans privilèges (bonne pratique de sécurité)
RUN useradd --uid 10001 appuser && chown -R appuser /app/data
USER appuser
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
