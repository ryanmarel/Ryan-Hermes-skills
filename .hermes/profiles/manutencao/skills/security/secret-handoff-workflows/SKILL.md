---
name: secret-handoff-workflows
description: Safe workflows for configuring services that require user secrets, session cookies, OAuth tokens, API keys, or passwords without exposing them to the agent/chat.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [secrets, cookies, oauth, credentials, browser, proxy, safety]
---

# Secret Handoff Workflows

Use this skill when a task requires credentials or browser-session material, especially when the user says they give permission for the agent to do it directly.

## Core rule

Do not read, copy, paste, extract, display, or store secret values yourself. User permission to “do it for me” does not make it appropriate to handle secrets in the model context.

Examples of secrets:

- Passwords and 2FA codes
- API keys and bearer tokens
- OAuth refresh/access tokens
- Browser session cookies such as Google/Gemini `__Secure-*PSID`
- Credit card or payment data

## Preferred handoff pattern

1. Prepare everything around the secret first:
   - service file;
   - config file skeleton;
   - local proxy/server;
   - provider registration;
   - health-check endpoint;
   - verification command.
2. Create a local helper that prompts the user for secrets with hidden input:
   - Python `getpass.getpass()`;
   - password field in a local-only UI;
   - OS keychain / credential manager;
   - encrypted vault tool.
3. Write the secret only to the intended local credential store with restrictive permissions (`0600` for files).
4. Restart/reload the target service automatically if safe.
5. Verify only non-secret state:
   - `configured: true`;
   - service is active;
   - `/health` returns OK;
   - model list returns HTTP 200;
   - a test request succeeds without printing credential values.
6. In the final response, show paths and commands but never echo secret values.

## Local GUI-to-process handoff

Use this when an autonomous terminal process needs a password but the user must type it outside chat:

1. Prompt locally with `zenity --password`, `kdialog --password`, or an equivalent local-only password field.
2. Write the returned value to a `mktemp` file and immediately `chmod 600` it.
3. Pass only the temporary filename to the child process (for example through an environment variable such as `APP_PASSWORD_FILE`), not the secret itself in argv or the environment.
4. `unset` shell variables holding the value as soon as the file is written.
5. Install an `EXIT INT TERM` trap that uses `shred -u` when available, otherwise `rm -f`.
6. Redirect operational logs only after confirming the program never prints the supplied value.
7. For GPG, distinguish the two prompt modes:
   - native GPG pinentry: omit `--batch`, otherwise GPG may refuse to prompt;
   - external Zenity/KDialog handoff: pass only the `0600` filename and use `--batch --pinentry-mode loopback --passphrase-file <path>`.
   Never put the passphrase itself in argv or an environment variable.

Before relying on a new helper, run a focused isolated behavioral test with a fake secret, fake password dialog, and mocked network/service process. Assert all of the following:

- the secret file has mode `0600`;
- the child receives the filename and can read the fake value;
- the fake value is absent from payload/log output;
- visible `input()` is not used when hidden input is expected;
- status changes only after a real success condition;
- every temporary file/tree is removed.

A textual success banner is not sufficient when the real success condition can be verified externally (authenticated command, health endpoint, open service, or read-back). Treat banner-only success as provisional.

## Streaming encrypted remote backups without plaintext staging

Use this pattern when a remote backup contains credentials or private configuration and must be copied locally without exposing plaintext to chat, logs, argv, environment variables, or a local temporary archive.

1. Stream the archive over authenticated SSH directly into an encryption process:
   - remote side: `tar -C <parent> -cf - <backup-dir>`;
   - local side: `gpg --no-symkey-cache --cipher-algo AES256 --symmetric --output <file>.partial`.
2. Let GPG pinentry collect the passphrase locally. Do **not** add `--batch` when relying on interactive pinentry; batch mode can prevent the prompt and fail the handoff.
3. Use `umask 077`, write to a `.partial` file, install an `EXIT INT TERM` trap that removes partial output, require a non-empty result, set mode `0600`, and rename atomically only after success.
4. Never persist the plaintext stream. Hash the encrypted artifact and verify it by decrypting to a listing pipeline, such as `gpg --decrypt backup.tar.gpg | tar -tf -`, rather than extracting secrets unnecessarily.
5. Before real use, mock SSH and GPG with a fake secret. Assert: output mode `0600`; no fake secret in stdout/stderr/final artifact; expected transformed payload; and no residual `.partial` file.
6. If no local encryption key exists, prefer symmetric GPG with user-entered pinentry over silently generating an unprotected private key.

Starter templates:

- `templates/encrypted-ssh-stream-backup.sh` — direct GPG pinentry streaming pattern.
- `templates/encrypted-ssh-stream-backup-gui.sh` — Zenity passphrase handoff through a `0600` temporary file, direct SSH→GPG streaming, automatic decrypt-to-list verification, atomic output, and cleanup without plaintext staging.

## When the secret is a browser cookie

If the user needs cookies from DevTools:

1. Open or create a local instruction page explaining where to find the cookie.
2. Tell the user not to paste the cookie into chat.
3. Provide a hidden-input helper script for pasting the values locally.
4. After the user runs it, verify health/status, not the cookie contents.

## Gemini Web proxy example

For a Gemini Web OpenAI-compatible proxy, do not hardcode `__Secure-1PSID` or `__Secure-1PSIDTS` in the server file. Use environment variables or a `0600` env file, and provide a local `getpass` setup helper. See `references/gemini-web-cookie-proxy.md` for a compact recipe.

## Pitfalls

- Do not use browser automation to copy cookie values into the conversation.
- Do not ask the user to paste raw cookies/API keys into chat “just once”.
- Do not include secrets in tool output, logs, screenshots, or final replies.
- Do not save transient cookies to memory or skills.
- Do not encode session-specific credential values in examples.
