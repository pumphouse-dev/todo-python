FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt

COPY src /app/src

USER 10001

CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} -w 1 src.app:app"]
