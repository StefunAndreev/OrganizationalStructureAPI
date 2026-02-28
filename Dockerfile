FROM python:3.12-slim

WORKDIR /app

COPY . .
COPY start.sh .
RUN chmod +x start.sh
RUN pip install --no-cache-dir -r requirements.txt