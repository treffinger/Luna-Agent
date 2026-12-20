#!/usr/bin/python3
import os
import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

from shared_models.config import Config, PhoneConfig, ProviderConfig

CONFIG_PATH = Path("/etc/voice/config.yml")
ASTERISK_PATH = Path("/etc/asterisk")
BASE_ENTRYPOINT = "/usr/local/bin/entrypoint.sh"


def escape(value: str) -> str:
    return value.replace(";", "\\;")


def load_config() -> Config:
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    try:
        return Config.model_validate({} if data is None else data)
    except ValidationError as error:
        sys.exit(f"Invalid {CONFIG_PATH.name}:\n{error}")


def render_pjsip(provider: ProviderConfig) -> str:
    server = escape(provider.server)
    username = escape(provider.username)
    password = escape(provider.password.get_secret_value())
    external = escape(provider.external_address)
    nat = f"external_media_address={external}\nexternal_signaling_address={external}\n" if external else ""
    return f"""[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0:5060
local_net=10.0.0.0/8
local_net=172.16.0.0/12
local_net=192.168.0.0/16
{nat}
[provider-auth]
type=auth
auth_type=userpass
username={username}
password={password}

[provider-aor]
type=aor
contact=sip:{server}
qualify_frequency=60

[provider]
type=endpoint
transport=transport-udp
context=reject-inbound
disallow=all
allow=alaw
aors=provider-aor
outbound_auth=provider-auth
from_user={username}
from_domain={server}
send_pai=yes
trust_id_outbound=yes
direct_media=no
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes

[provider-registration]
type=registration
transport=transport-udp
server_uri=sip:{server}
client_uri=sip:{username}@{server}
contact_user={username}
outbound_auth=provider-auth
retry_interval=60
forbidden_retry_interval=600
max_retries=10000
"""


def render_ari(password: str) -> str:
    return f"""[general]
enabled=yes

[voice]
type=user
password={password}
"""


def configure(phone: PhoneConfig | None) -> None:
    pjsip_path = ASTERISK_PATH / "pjsip.conf"
    ari_path = ASTERISK_PATH / "ari.conf"
    if not phone:
        pjsip_path.unlink(missing_ok=True)
        ari_path.unlink(missing_ok=True)
        print("Phone calls are disabled.", flush=True)
        return
    pjsip_path.write_text(render_pjsip(phone.provider))
    ari_path.write_text(render_ari(escape(phone.ari_password.get_secret_value())))


def main() -> None:
    configure(load_config().phone)
    os.execv(BASE_ENTRYPOINT, [BASE_ENTRYPOINT, *sys.argv[1:]])


if __name__ == "__main__":
    main()
