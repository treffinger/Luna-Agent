FROM mcr.microsoft.com/playwright/mcp:latest

USER root
COPY live_view.js /opt/live-view/live_view.js
RUN chmod -R a+rX /opt/live-view \
    && mkdir /mnt/browser && chown node:node /mnt/browser
USER node
