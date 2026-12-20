import json
import time
from threading import Event, Thread
from typing import Callable
from urllib.parse import urlencode

import requests
from websockets.sync.client import connect

from logger import logger

APP = "voice"
RECONNECT_SECONDS = 5
TIMEOUT_SECONDS = 10

type AriListener = Callable[[dict | None], None]


class AriClient:
    def __init__(self, host: str, username: str, password: str) -> None:
        self._host = host
        self._auth = (username, password)
        self._connected = Event()
        self._listener: AriListener | None = None
        self._is_cleaned_up = False

    @property
    def is_connected(self) -> bool:
        return self._connected.is_set()

    def start(self) -> None:
        Thread(target=self._consume_events, daemon=True).start()

    def listen(self, listener: AriListener | None) -> None:
        self._listener = listener

    def originate(
        self, channel_id: str, endpoint: str, ring_seconds: int, max_seconds: int, caller_id: str | None
    ) -> None:
        params = {"endpoint": endpoint, "app": APP, "channelId": channel_id, "timeout": ring_seconds}
        if caller_id:
            params["callerId"] = caller_id
        self._request("POST", "/channels", params, {"variables": {"TIMEOUT(absolute)": str(max_seconds)}})

    def create_media_channel(self, channel_id: str) -> str:
        self._request(
            "POST",
            "/channels/externalMedia",
            {
                "app": APP,
                "channelId": channel_id,
                "external_host": "INCOMING",
                "connection_type": "server",
                "transport": "websocket",
                "encapsulation": "none",
                "format": "alaw",
                "transport_data": "f(json)",
            },
        )
        response = self._request(
            "GET", f"/channels/{channel_id}/variable", {"variable": "MEDIA_WEBSOCKET_CONNECTION_ID"}
        )
        return response.json()["value"]

    def media_url(self, connection_id: str) -> str:
        return f"ws://{self._host}/media/{connection_id}"

    def bridge(self, bridge_id: str, channel_ids: list[str]) -> None:
        self._request("POST", "/bridges", {"type": "mixing", "bridgeId": bridge_id})
        self._request("POST", f"/bridges/{bridge_id}/addChannel", {"channel": ",".join(channel_ids)})

    def send_dtmf(self, channel_id: str, digits: str) -> None:
        self._request("POST", f"/channels/{channel_id}/dtmf", {"dtmf": digits})

    def hangup(self, channel_id: str) -> None:
        self._delete(f"/channels/{channel_id}")

    def destroy_bridge(self, bridge_id: str) -> None:
        self._delete(f"/bridges/{bridge_id}")

    def _delete(self, path: str) -> None:
        try:
            response = requests.delete(f"http://{self._host}/ari{path}", auth=self._auth, timeout=TIMEOUT_SECONDS)
            if response.status_code != 404:
                response.raise_for_status()
        except requests.RequestException as e:
            logger.warning(f"Could not delete {path} in Asterisk: {e}")

    def _request(
        self, method: str, path: str, params: dict | None = None, body: dict | None = None
    ) -> requests.Response:
        response = requests.request(
            method,
            f"http://{self._host}/ari{path}",
            params=params,
            json=body,
            auth=self._auth,
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response

    def _consume_events(self) -> None:
        query = urlencode({"app": APP, "api_key": ":".join(self._auth)})
        while True:
            try:
                with connect(f"ws://{self._host}/ari/events?{query}", max_size=None) as events:
                    self._hang_up_orphans()
                    self._connected.set()
                    logger.info("Connected to Asterisk.")
                    for event in events:
                        self._dispatch(json.loads(event))
            except Exception as e:
                logger.warning(f"Connection to Asterisk failed: {e}")
            if self._connected.is_set():
                self._connected.clear()
                self._dispatch(None)
            time.sleep(RECONNECT_SECONDS)

    def _dispatch(self, event: dict | None) -> None:
        listener = self._listener
        if not listener:
            return
        try:
            listener(event)
        except Exception as e:
            logger.error("Could not handle an Asterisk event.", exc_info=e)

    def _hang_up_orphans(self) -> None:
        if self._is_cleaned_up:
            return

        for channel in self._request("GET", "/channels").json():
            self.hangup(channel["id"])
        for bridge in self._request("GET", "/bridges").json():
            self.destroy_bridge(bridge["id"])
        self._is_cleaned_up = True
