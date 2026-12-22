FROM docker.io/library/python:3.15-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/

RUN useradd --create-home app
USER app

CMD ["python", "src/main.py"]
