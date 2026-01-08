FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    POKEAPI_CACHE_DIR=/cache

WORKDIR /app

# Packaging metadata references README.md in pyproject.toml
COPY pyproject.toml README.md /app/
COPY src /app/src

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

RUN mkdir -p /cache

# Default transport: stdio
ENTRYPOINT ["python", "-m", "pokeapi_mcp"]

