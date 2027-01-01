# Agent rules

## Purpose and ownership
This repository is a deployment wrapper for miztertea/nim-proxy, not a new gateway implementation. Keep the upstream binary and MIT attribution intact.

## Runtime
- Deploy the root Dockerfile; HTTP binds to 0.0.0.0:8000.
- The container runs as UID/GID 10001. `/data` must be writable.
- The entrypoint is `python3 /app/bootstrap.py`, which initializes the configuration and execs `/nim-proxy`.
- Do not assume NVIDIA_API_KEY is supported: the upstream application reads `/data/config.json`.

## Private configuration
- Supply base64 upstream StoredConfig JSON through NIM_BOOTSTRAP_B64, or consecutive NIM_BOOTSTRAP_PART_01 through NIM_BOOTSTRAP_PART_32 variables.
- An existing config.json always wins; never overwrite it during ordinary restarts.
- Require a superuser, an enabled NVIDIA key owned by that user, and keyed client authentication before starting a fresh instance.
- Never commit passwords, NVIDIA keys, client keys, seeds, config stores, or history. Keep credentials outside this checkout.
- The base64 encoding is transport, not encryption. Use private hosting environment variables.

## Verification and changes
- `/health` returning 200 with `ok` proves process health, not model availability.
- Verify unauthenticated `/v1/models` returns 401, then test authenticated models, real chat text, and SSE text plus normal completion.
- GET /api/config exposes key summaries at the top-level nim_keys field. Do not count upstream.nim_keys in that response.
- A listed NVIDIA model may still return 404 or time out. HTTP 200 or [DONE] without content is not a passing stream.
- Treat tool emission and a complete multi-turn tool loop as separate checks.
- Preserve a rollback commit before functional changes. Documentation-only commits do not require redeploying the running app.

## Storage and boundaries
- A writable container layer is not a verified persistent volume. Do not promise changes/history survive redeployment without checking a mount and exercising preservation.
- Keep the original environment seed and off-platform backups.
- Do not stop unrelated instances or copy their users, credentials, or history.
