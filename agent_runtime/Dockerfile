FROM docker.io/library/python:3.15-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY agent_runtime/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY packages/shared_models /packages/shared_models
RUN pip install --no-cache-dir /packages/shared_models
COPY agent_runtime/src/ src/
RUN chmod -R a+rX src

RUN useradd --create-home --uid 1000 app
COPY agent_runtime/entrypoint.sh .

ENTRYPOINT ["sh", "/app/entrypoint.sh"]
CMD ["python", "src/main.py"]
