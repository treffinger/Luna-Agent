FROM docker.io/andrius/asterisk:22.12.0_debian-trixie

RUN test -f /usr/lib/asterisk/modules/chan_websocket.so \
    && test -f /usr/lib/asterisk/modules/res_websocket_client.so

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3-pydantic python3-yaml \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONPATH=/opt/python
COPY packages/shared_models/src/ /opt/python/

COPY --chmod=644 asterisk/config/ /etc/asterisk/
COPY --chmod=755 asterisk/entrypoint.py /usr/local/bin/voice-entrypoint.py

ENTRYPOINT ["/usr/local/bin/voice-entrypoint.py"]
CMD ["/usr/sbin/asterisk", "-f", "-vvv", "-T", "-U", "asterisk", "-p"]
