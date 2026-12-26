# Image unique pour le serveur web et le worker de calcul.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
# requirements-image.txt fige les versions testées : reconstruire donne la même image.
COPY backend/requirements.txt backend/requirements-image.txt ./
RUN pip install -r requirements.txt -c requirements-image.txt
COPY backend/ .

RUN useradd --create-home openstats && mkdir -p /data && chown openstats /data
USER openstats
EXPOSE 8000
CMD ["gunicorn", "-c", "gunicorn_conf.py", "run:app"]
