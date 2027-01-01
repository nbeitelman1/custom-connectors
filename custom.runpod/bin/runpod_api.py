#!/usr/bin/env python3
"""RunPod REST v2 helper — authenticated through the custom.runpod connection.

Usage:
  runpod_api.py list-pods
  runpod_api.py gpu-types
  runpod_api.py get-pod <pod_id>
  runpod_api.py request <METHOD> <path> [json-body]

The credential is never read by this script; dynamic_credentials places a
surrogate on the request and the runtime swaps in the real key only for the
registered hosts (rest.runpod.io, api.runpod.ai).
"""
import json
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://rest.runpod.io/v1"
HOSTS = ["rest.runpod.io", "api.runpod.ai"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method: str, path: str, body: dict | None = None):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    add_surrogate_to_request(request, "custom.runpod", allowed_hosts=HOSTS)
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=60) as response:
        return read_json_response(response)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "list-pods":
            out = call("GET", "/pods")
        elif cmd == "gpu-types":
            out = call("GET", "/gpu-types")
        elif cmd == "get-pod" and len(rest) == 1:
            out = call("GET", f"/pods/{rest[0]}")
        elif cmd == "request" and len(rest) >= 2:
            body = json.loads(rest[2]) if len(rest) > 2 else None
            out = call(rest[0].upper(), rest[1], body)
        else:
            print(__doc__)
            return 2
    except Exception as exc:  # surface status plainly; never print headers/auth
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(out, indent=2)[:6000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
