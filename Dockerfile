FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY repoarch ./repoarch

RUN pip install --no-cache-dir .

ENTRYPOINT ["repoarch"]
CMD ["--help"]
