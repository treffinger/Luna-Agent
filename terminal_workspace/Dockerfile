FROM docker.io/library/debian:trixie-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        # Basic tools
        ca-certificates \
        curl \
        git \
        zip \
        unzip \
        # Build tools
        build-essential \
        cmake \
        # Programming languages
        python3 \
        python3-venv \
        default-jdk-headless \
        # Documents
        libreoffice-nogui \
        pandoc \
        # LaTeX
        texlive-full \
        # PDF and OCR
        qpdf \
        poppler-utils \
        ghostscript \
        tesseract-ocr \
        tesseract-ocr-deu \
        tesseract-ocr-eng \
        # Image, audio and video
        imagemagick \
        ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY terminal_workspace/agent-requirements.txt /opt/agent/requirements.txt
RUN python3 -m venv /opt/agent/venv \
    && /opt/agent/venv/bin/pip install --no-cache-dir -r /opt/agent/requirements.txt

COPY terminal_workspace/requirements.txt /opt/server/requirements.txt
RUN python3 -m venv /opt/server/venv \
    && /opt/server/venv/bin/pip install --no-cache-dir -r /opt/server/requirements.txt
COPY packages/shared_models /packages/shared_models
RUN /opt/server/venv/bin/pip install --no-cache-dir /packages/shared_models
COPY terminal_workspace/src/ /opt/server/src/
RUN chmod -R a+rX /opt/server/src

RUN useradd --create-home --uid 1000 agent \
    && mkdir /mnt/attachments /mnt/browser /mnt/builtin-skills /mnt/skills \
    && chown agent:agent /mnt/attachments /mnt/browser
ENV PATH="/opt/agent/venv/bin:$PATH"
USER agent
WORKDIR /home/agent

EXPOSE 8000

CMD ["/opt/server/venv/bin/python", "/opt/server/src/main.py"]
