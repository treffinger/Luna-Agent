FROM docker.io/library/python:3.15-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY tool_container/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY packages/shared_models /packages/shared_models
RUN pip install --no-cache-dir /packages/shared_models
COPY tool_container/src/ src/

RUN useradd --create-home app
USER app

CMD ["python", "src/main.py"]
