# RunPod (api.runpod.io)

- `custom.runpodio` is the second RunPod connector registration, aimed at the `api.runpod.io` host family. It authenticates with a registered `api_key` credential and calls only `api.runpod.io` and `rest.runpod.io`.

- Status, stated plainly: this connector is a registered scaffold. It ships its descriptor (`connector.yaml`) and this doc, and no helper script yet. The working RunPod REST helper lives in the sibling `custom.runpod` connector in this repo.

## Connect

- The connection is registered with these details. Reuse them to reconnect:

```json
{
  "provider": "runpodio",
  "auth_scheme": "api_key",
  "api_hosts": ["api.runpod.io", "rest.runpod.io"]
}
```

## Credentials

- The registered connection holds the credential. Helpers import the connector runtime's `dynamic_credentials` module, which returns an `hsurr:` surrogate and places it where the provider reads the key. The real credential is swapped in only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask anyone to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

## Limits

- No operations are documented yet, because no helper has been built or verified for this registration. Treat anything beyond the registration itself as untested.

- If you need RunPod today, use `custom.runpod` and its `bin/runpod_api.py` helper.
