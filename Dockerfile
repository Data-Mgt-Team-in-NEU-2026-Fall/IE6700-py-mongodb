# Optional application container: run ie6700-mongo without a local Python installation.
#   docker compose run --rm app ie6700-mongo status
# Credentials are passed at run time (see docker-compose.yaml); no .env file is copied in.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    IE6700_SEED_DIR=/opt/ie6700/seed

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY mongo/seed /opt/ie6700/seed

RUN python -m pip install --upgrade pip \
    && python -m pip install .

CMD ["ie6700-mongo", "--help"]
