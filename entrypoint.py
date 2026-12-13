#!/usr/bin/env python3
"""Generate sing-box config from env vars and run it.

Env:
  PORT               - Render injects this (default 10000)
  VLESS_UUID         - required, the VLESS user id
  WS_PATH            - default /vless
  UPSTREAM_PROXY_URL - optional, e.g. http://TOKEN@host:7124
                       when set, all traffic goes through that HTTP proxy
                       (Japan residential when one is drawn again);
                       when empty, traffic exits directly from Render.
"""
import json
import os
import subprocess
import sys
from urllib.parse import urlparse

port = int(os.environ.get("PORT", "10000"))
uuid = os.environ.get("VLESS_UUID", "").strip()
ws_path = os.environ.get("WS_PATH", "/vless").strip() or "/vless"
upstream_url = os.environ.get("UPSTREAM_PROXY_URL", "").strip()

if not uuid:
    print("VLESS_UUID is required", file=sys.stderr)
    sys.exit(1)

if upstream_url:
    u = urlparse(upstream_url)
    if u.scheme not in ("http", "https") or not u.hostname or not u.port:
        print("UPSTREAM_PROXY_URL must look like http://user:pass@host:port",
              file=sys.stderr)
        sys.exit(1)
    proxy_outbound = {
        "tag": "proxy",
        "type": "http",
        "server": u.hostname,
        "server_port": u.port,
        "username": u.username or "",
        "password": u.password or "",
    }
    print(f"upstream: http proxy {u.hostname}:{u.port} (exit via upstream)",
          flush=True)
else:
    proxy_outbound = {"tag": "proxy", "type": "direct"}
    print("upstream: none (exit directly from Render)", flush=True)

config = {
    "log": {"level": "info"},
    "inbounds": [
        {
            "type": "vless",
            "tag": "vless-in",
            "listen": "0.0.0.0",
            "listen_port": port,
            "users": [{"uuid": uuid, "flow": ""}],
            "transport": {"type": "ws", "path": ws_path},
        }
    ],
    "outbounds": [
        proxy_outbound,
        {"tag": "direct", "type": "direct"},
        {"tag": "block", "type": "block"},
    ],
    "route": {
        "rules": [
            {"action": "sniff"},
        ],
        "final": "proxy",
        "auto_detect_interface": True,
    },
}

with open("/tmp/config.json", "w") as f:
    json.dump(config, f, indent=2)

check = subprocess.run(
    ["sing-box", "check", "-c", "/tmp/config.json"],
    capture_output=True, text=True)
print(check.stdout)
print(check.stderr, file=sys.stderr)
if check.returncode != 0:
    sys.exit(check.returncode)

import shutil
sb = shutil.which("sing-box") or "/usr/local/bin/sing-box"
os.execv(sb, ["sing-box", "run", "-c", "/tmp/config.json"])
