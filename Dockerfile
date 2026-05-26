FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8000
ENV DB_PATH=/var/data/data.db

RUN mkdir -p /var/data

COPY . /app

EXPOSE 8000

CMD ["python", "app.py"]
