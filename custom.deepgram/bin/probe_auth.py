"""Deepgram credential probe via the Secure Vault surrogate path.

Calls GET https://api.deepgram.com/v1/auth/token (a harmless read that
validates the key) with the stored custom.deepgram credential, using the
Token-prefixed header Deepgram requires (see bin/deepgram_auth.py).
Prints only the HTTP status; on success no body content (it may describe
the key), on error the error body preview. Never any key value.
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deepgram_auth import apply_deepgram_auth


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")


req = urllib.request.Request("https://api.deepgram.com/v1/auth/token")
apply_deepgram_auth(req)
try:
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=30) as resp:
        body = resp.read()
        print(json.dumps({"status": resp.status, "auth": "ok", "body_len": len(body)}))
except urllib.error.HTTPError as e:
    body = e.read().decode("utf-8", "replace")[:300]
    print(json.dumps({"status": e.code, "error_body_preview": body}))
except Exception as e:
    print(json.dumps({"status": "transport_error", "error": type(e).__name__ + ": " + str(e)[:200]}))
