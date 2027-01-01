# RunPod (REST)

- `custom.runpod` connects an AI agent to RunPod through its REST API. It authenticates with a registered `api_key` credential and calls only `rest.runpod.io` and `api.runpod.ai`.

- The helper is `bin/runpod_api.py`. It talks to the REST base `https://rest.runpod.io/v1` and never reads the credential itself.

## Connect

- The connection is registered with these details. Reuse them to reconnect:

```json
{
  "provider": "runpod",
  "auth_scheme": "api_key",
  "api_hosts": ["rest.runpod.io", "api.runpod.ai"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 bin/runpod_api.py list-pods
```

## Credentials

- The registered connection holds the credential. The helper imports the connector runtime's `dynamic_credentials` module, which returns an `hsurr:` surrogate and places it where the provider reads the key. The real credential is swapped in only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask anyone to paste one in chat.

- Keep redirects disabled on authenticated requests. The helper refuses redirects.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

## List pods

- `list-pods` reads the pods on the account.

```text
python3 bin/runpod_api.py list-pods
```

## List GPU types

- `gpu-types` reads the GPU types RunPod offers.

```text
python3 bin/runpod_api.py gpu-types
```

## Get one pod

- `get-pod` reads a single pod by the pod ID you pass in.

```text
python3 bin/runpod_api.py get-pod <pod_id>
```

## Raw request

- `request` sends an arbitrary REST call to the v1 base, with an optional JSON body. Use it for endpoints the named commands do not cover.

```text
python3 bin/runpod_api.py request <METHOD> <path> [json-body]
```

## Recover from errors

- The helper prints errors as `ERROR: <type>: <message>` and never prints headers or auth material.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- Output is truncated to the first 6000 characters of JSON.

- This doc describes the helper as shipped. Endpoints beyond the four commands above are reachable through `request` but are not individually documented here.
