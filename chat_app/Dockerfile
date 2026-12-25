FROM docker.io/library/node:26-slim AS assets

WORKDIR /app
COPY chat_app/frontend/package.json chat_app/frontend/package-lock.json ./
RUN npm ci
COPY chat_app/frontend/ ./
RUN npm run build

FROM docker.io/library/python:3.15-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY chat_app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY packages/shared_models /packages/shared_models
RUN pip install --no-cache-dir /packages/shared_models
COPY VERSION .
COPY chat_app/src/ src/
COPY --from=assets /app/dist/ src/static/
RUN chmod -R a+rX src VERSION

RUN useradd --create-home --uid 1000 app \
    && install -d -o app -g app /attachments /history /push
COPY chat_app/entrypoint.sh .

EXPOSE 5000

ENTRYPOINT ["sh", "/app/entrypoint.sh"]
CMD ["gunicorn", "--chdir", "src", "--config", "src/gunicorn.conf.py", "main:app"]
