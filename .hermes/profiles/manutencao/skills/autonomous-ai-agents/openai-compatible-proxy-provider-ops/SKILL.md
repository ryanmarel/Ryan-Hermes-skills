---
name: openai-compatible-proxy-provider-ops
description: Configure and verify Hermes custom providers backed by local OpenAI-compatible proxy servers, including browser/session-backed model shims used as fallback providers.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, custom-provider, openai-compatible, proxy, fallback, systemd]
---

# OpenAI-Compatible Proxy Provider Operations

Use this skill when the user wants Hermes to use a local OpenAI-compatible proxy endpoint as a provider, especially when the endpoint is a shim around another service or browser/session-backed model rather than a normal API-key provider.

This is a configuration/verification skill for the class of task. For official Hermes commands and protected core behavior, still load `hermes-agent` first and treat the live docs as authoritative.

## Goals

- Keep the user's primary model/provider unchanged unless they explicitly ask to switch.
- Prefer fallback provider configuration when the user wants cost control or says the proxy should only be used after GPT/Codex fails.
- Keep session cookies and remote-account secrets out of skills, memory, source files, and chat transcripts.
- Verify the proxy with real local HTTP calls and `hermes fallback list`, not just by writing files.

## Recommended workflow

1. **Create the proxy server**
   - Implement a minimal OpenAI-compatible surface:
     - `GET /health`
     - `GET /v1/models`
     - `POST /v1/chat/completions`
   - For chat completions, return OpenAI-shaped JSON with `choices[0].message.content`.
   - If clients may request streaming, either implement SSE chunks or return a clear unsupported error.

2. **Use environment files for secrets**
   - Do not hardcode cookies/tokens in the Python file.
   - Put remote session cookies in a local env file such as `~/.hermes/<proxy>.env` and set mode `0600`.
   - Put only a local proxy bearer token in Hermes `.env`, referenced by `key_env`.

3. **Install dependencies safely**
   - On PEP 668 systems, prefer a venv. If `ensurepip`/`python3-venv` is unavailable and the user wants the current machine configured now, user-site install with `pip3 install --user --break-system-packages ...` can be a pragmatic fallback.
   - Record the actual package/import names when they differ. Example observed for Gemini Web: PyPI package `gemini-webapi`, import module `gemini_webapi`; some snippets use `gemini_web_api`, so a compatibility import can avoid confusion.

4. **Run as a user service when durable**
   - Use a user systemd service for long-running local proxies:
     ```ini
     [Service]
     EnvironmentFile=%h/.hermes/<proxy>.env
     ExecStart=/usr/bin/python3 %h/.hermes/<proxy>.py
     Restart=on-failure
     ```
   - Then run:
     ```bash
     systemctl --user daemon-reload
     systemctl --user enable --now <service>.service
     ```

5. **Register as a Hermes custom provider**
   - Add a `providers.<name>` entry in `~/.hermes/config.yaml`:
     ```yaml
     providers:
       example_proxy:
         name: Example Proxy
         api: http://127.0.0.1:8000/v1
         key_env: EXAMPLE_PROXY_KEY
         default_model: example-model
         models:
           example-model:
             context_length: 100000
         discover_models: false
     ```
   - Use provider identity `custom:<name>` in runtime/fallback entries.
   - If the local proxy exposes multiple usable models from `GET /v1/models`, do not leave only the current `*-high` model registered when the user asks for model choice. Enumerate all returned model ids under `providers.<name>.models` and set approximate `context_length` values, or set `discover_models: true` if the picker/runtime should refresh from the endpoint.
   - Be careful with `hermes config set providers.<name>.models '<json>'`: some versions save the JSON literal as a YAML string instead of a mapping. Verify by reading/parsing `~/.hermes/config.yaml`; if `models` is a string, fix it with a YAML-aware edit/script so it becomes a real mapping.

6. **Configure fallback without changing primary**
   - If the user wants fallback behavior, add to `fallback_providers` and leave `model.provider`/`model.default` unchanged:
     ```yaml
     fallback_providers:
       - provider: custom:example_proxy
         model: example-model
         base_url: http://127.0.0.1:8000/v1
     ```

7. **Verify before reporting done**
   - `systemctl --user status <service>.service --no-pager`
   - `curl -s http://127.0.0.1:<port>/health`
   - `curl -s -H 'Authorization: Bearer <local-key>' http://127.0.0.1:<port>/v1/models`
   - If the task is to expose more than one model, compare the `/v1/models` ids with `providers.<name>.models` in `~/.hermes/config.yaml` and run at least one real `hermes chat -q ... --provider custom:<name> --model <non-default-model>` smoke test.
   - `hermes fallback list` if fallback was configured
   - `hermes config check`
   - If remote cookies/secrets are not configured yet, verify that `/v1/chat/completions` returns an explicit configuration error rather than hanging.

## Pitfalls

- **Do not put account cookies in source.** User examples often show placeholders in code. Replace that with env vars and tell the user exactly where to paste the cookies out-of-band.
- **Fallback is not MoA.** When the user wants Gemini/another model only after GPT/Codex failure or exhaustion, use `fallback_providers`, not simultaneous multi-agent/MoA calls.
- **Provider key format matters.** Named custom providers are referenced as `custom:<provider_key>`, not bare `custom`, in durable config such as fallback chains.
- **Package name may not equal import name.** Verify with a real import probe and patch the server accordingly.
- **A partially configured proxy can still be a successful setup step.** It is acceptable to report service/config ready and cookies pending, as long as health/models/config are verified and chat returns the expected missing-cookie error.

## References

- `references/openai-compatible-web-proxy-fallback.md` — condensed pattern from a Gemini Web proxy setup: package/import names, config shape, systemd service, and verification commands.
