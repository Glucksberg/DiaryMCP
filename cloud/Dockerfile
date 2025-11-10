FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV DIARYMCP_DB_PATH=/app/data/diarymcp.sqlite

EXPOSE 8000

CMD ["uvicorn", "cloud.orchestrator.api:app", "--host", "0.0.0.0", "--port", "8000"]
