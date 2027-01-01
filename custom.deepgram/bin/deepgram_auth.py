"""Deepgram authentication for the stored custom.deepgram credential.

Deepgram requires the header ``Authorization: Token <key>``. The
registered placement (``custom_header:Authorization``) sends the bare
surrogate as the header value, which Deepgram rejects with 401.

This helper formats the header as ``Token <surrogate>``. Whether that
works depends on the egress proxy replacing a surrogate embedded in a
header value; the bundled ``dynamic_credentials`` helper offers no such
guarantee, and as of Oct 29, 2026 a probe using this helper still
returns 401 (see CONNECTOR.md). Use this helper for every Deepgram call
from this connector — never the bare placement — and treat Deepgram as
unverified until a probe through this helper returns 200.

Never put a real key, token, or password in this file, in arguments,
in environment variables, or in logs. The value handled here is only
the ``hsurr:`` surrogate; the real credential is swapped in by the
egress proxy, if at all.
"""
import sys
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import dynamic_credential_entry, ensure_allowed_url

DEEPGRAM_HOSTS = ["api.deepgram.com"]


def apply_deepgram_auth(request, credential_name="custom.deepgram"):
    """Attach ``Authorization: Token <surrogate>`` to a Deepgram request."""
    ensure_allowed_url(request.full_url, DEEPGRAM_HOSTS)
    entry = dynamic_credential_entry(credential_name)
    surrogate = str(entry["surrogate"]).strip()
    if not surrogate.startswith("hsurr:"):
        raise RuntimeError("non-surrogate credential value returned")
    request.add_header("Authorization", f"Token {surrogate}")
    return request
