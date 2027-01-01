# Custom Connectors

API connectors that let an AI agent use real services on your behalf: renting GPUs on RunPod, transcribing speech with Deepgram, and running Apple Shortcuts through ThatApp.

Each connector is a small, self-contained folder: a descriptor (`connector.yaml`), an operations doc (`CONNECTOR.md`), and, where one exists, a helper script in `bin/`. The doc teaches the agent how to operate that one service. The helper makes the calls.

## The credential model, plainly

**API keys never live in this repo.** Not in the docs, not in the scripts, not in the examples.

Every connector here authenticates through a registered connection held in a secure vault, outside the code. A helper never reads the real key. Instead it asks the connector runtime for a surrogate value (an `hsurr:` placeholder), attaches that surrogate to the request, and the runtime swaps in the real credential only when the request is approved and headed to a host that connector registered. Redirects are refused on authenticated requests, and helpers never print headers or auth material.

That design is the point of the pack: you can publish the connector, share it, and read every line of it, and there is still nothing in it worth stealing.

## Connectors in this pack

| Folder | Service | What it does | Ships |
| --- | --- | --- | --- |
| `custom.runpod` | RunPod (REST) | List pods, list GPU types, fetch one pod, or send a raw REST call against `rest.runpod.io/v1` | `bin/runpod_api.py` |
| `custom.runpodio` | RunPod (api.runpod.io) | Second RunPod registration for the `api.runpod.io` host family | Descriptor and doc only. No helper yet, and the doc says so |
| `custom.deepgram` | Deepgram | Speech-to-text and text-to-speech API access, with a credential probe and the `Authorization: Token <key>` header formatting Deepgram requires | `bin/deepgram_auth.py`, `bin/probe_auth.py` |
| `custom.thatapp` | ThatApp | Run Apple Shortcuts on your own devices through ThatApp's hosted MCP server, with an allowlist of five operations | `bin/client.py` |

Two honesty notes, because a connector pack should not oversell:

- The Deepgram doc records a real, unresolved verification failure: its stored-credential probe returned HTTP 401, and the doc lays out the two possible causes and the recovery order instead of pretending it works. Read that section before relying on it.
- `custom.runpodio` is a scaffold. The working RunPod helper is in `custom.runpod`.

## How to adapt these

1. Copy the connector folder you want.
2. Register the connection with your own credential, using the provider, auth scheme, and host list in that connector's `CONNECTOR.md`. Your key goes into your vault or secret store, never into a file here.
3. Point the helper at your runtime's credential module. As shipped, the helpers import `dynamic_credentials` from the Muse connector runtime and use its surrogate flow. Outside that runtime, replace that one import with your own secret source (an environment variable read at call time is the simple version) and keep the rest of the helper as is.
4. Keep the guardrails: fixed host allowlists, no redirects on authenticated requests, no credentials in arguments, logs, or docs, and an allowlist of operations where the service is powerful (see ThatApp's `ALLOWED_TOOLS`).

## Layout

```text
custom.runpod/      connector.yaml, CONNECTOR.md, bin/runpod_api.py
custom.runpodio/    connector.yaml, CONNECTOR.md
custom.deepgram/    connector.yaml, CONNECTOR.md, bin/deepgram_auth.py, bin/probe_auth.py
custom.thatapp/     connector.yaml, CONNECTOR.md, bin/client.py
```

## License

MIT. See `LICENSE`.
