FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 app
COPY api/commun.py api/main_securisee.py ./api/
COPY models/model.pkl ./models/
RUN chmod 0555 /app /app/api /app/models && chmod 0444 api/*.py models/model.pkl
USER app
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api.main_securisee:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-proxy-headers", "--no-server-header", "--ssl-certfile", "/certs/server.pem", "--ssl-keyfile", "/certs/server.key"]
