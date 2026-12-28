FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt requirements-hosted.txt ./
RUN pip install --no-cache-dir -r requirements-hosted.txt
COPY app ./app
RUN useradd --create-home coach && mkdir data && chown coach data
USER coach
CMD ["uvicorn", "app.server:app", "--host", "0.0.0.0", "--port", "8765", "--proxy-headers", "--forwarded-allow-ips", "*"]
