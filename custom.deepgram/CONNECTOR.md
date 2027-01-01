# Deepgram

- `custom.deepgram` connects Muse to the Deepgram API for speech to text and text to speech. It authenticates with the registered `api_key` credential and calls only `api.deepgram.com`.

- Helpers live in `bin/` (beside this doc). `probe_auth.py` checks the stored credential with a harmless read against the auth token endpoint and prints only the HTTP status. `deepgram_auth.py` is the canonical auth helper: it formats the header Deepgram requires, `Authorization: Token <surrogate>`, because the registered placement alone sends the bare value and Deepgram rejects it. Every Deepgram call from this connector must go through `deepgram_auth.apply_deepgram_auth`, never through the bare placement.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect.

```json
{
  "provider": "deepgram",
  "auth_scheme": "api_key",
  "placement": "custom_header:Authorization",
  "api_hosts": ["api.deepgram.com"]
}
```

- Deepgram's own docs require the key in the Authorization header with a Token prefix, as in `Authorization: Token YOUR_DEEPGRAM_API_KEY`. The registered placement above sends the stored secret as the bare Authorization header value, which does not express that prefix. This mismatch is the known open issue in the verification section below.

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 bin/probe_auth.py
```

## Credentials

- The registered connection holds the credential. Helpers import the connector runtime's `dynamic_credentials` module, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Verify the stored credential

- `probe_auth.py` sends GET `https://api.deepgram.com/v1/auth/token` through the surrogate path, using the Token-prefixed header from `deepgram_auth.py`. A 200 result means the stored credential validates. The probe reads only, changes nothing, and generates nothing billable.

- Verification status as of Oct 29, 2026: FAILED, twice over. The bare-placement probe returned HTTP 401 with body `Invalid credentials.`, and the Token-prefixed probe through `deepgram_auth.py` returned the identical HTTP 401 with body `Invalid credentials.` The two failures have different explanations and the probe cannot distinguish them: (a) the egress proxy may not replace a surrogate embedded in a larger header value, so Deepgram receives a literal surrogate instead of the real key; or (b) the stored key value itself may be wrong (e.g., a paste error at submission). The bundled surrogate docs give no substring-replacement guarantee, and re-registering cannot help: the available placements (bearer, bare custom header, query param, path segment) still cannot express the Token prefix, and Deepgram accepts Bearer only for short-lived JWTs from `/auth/grant`, not for API keys. Do not report the credential as verified.

- Recovery, in order: (1) You re-submit the Deepgram key fresh through the Secure Vault form (never in chat) and the probe is re-run — if it then returns 200, cause was (b) and the connector is fixed. (2) If a confirmed-fresh key still returns 401, cause is (a) and the stored-credential path is fundamentally unusable for Deepgram: the test call must use a fallback STT whose auth the surrogate path can express (OpenAI transcription over the already-connected bearer credential is the ready fallback), and Deepgram must stay out of the live pipeline until a probe passes. Do not fake success by reporting the helper as a fix while the probe fails.

## Recover from errors

- HTTP 401 means the credential was rejected. Check the placement and the key value before retrying, and do not resend the same request unchanged after a rejection.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- The connector cannot express Deepgram's Token prefixed Authorization header through the registered placement, and the Token-prefixed surrogate probe also fails as of Oct 29, 2026, so Deepgram calls through this connector are unverified. Until a probe returns 200, Deepgram is NOT usable for streaming STT in the test call; the ready fallback is OpenAI transcription via the already-connected bearer credential.

- Streaming transcription, Flux turn detection, and Aura text to speech through this connector are untested.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
