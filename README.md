# Fresh NVIDIA NIM gateway on DeployVera

This is a deployment wrapper for [miztertea/nim-proxy](https://github.com/miztertea/nim-proxy), not an independently authored gateway. All gateway functionality and the embedded dashboard come from that MIT-licensed upstream project. The upstream binary is unchanged, pinned to image digest `sha256:2cbd7245af85d1082ad22b5a303e7aba96be64d52a3e1b93d6e2feea041b18d5`, source revision `89426631e9a6b6cb9342e72ccf38e230daab1592`.

Deploy using this Dockerfile on port **8000**. The container runs as UID/GID 10001 and binds to `0.0.0.0`.

## Private runtime configuration

Set `NIM_BOOTSTRAP_B64` to base64-encoded upstream `StoredConfig` JSON through the hosting platform's private environment variables. For larger seeds, split the encoded string into consecutive `NIM_BOOTSTRAP_PART_01` through `NIM_BOOTSTRAP_PART_32` variables; the bootstrap concatenates them in order. The single variable takes precedence when both methods are present. Base64 is transport encoding, not encryption. Do not put actual keys, passwords, configuration stores, or history in this repository. The seed requires a superuser, NVIDIA API keys, and keyed client authentication; the instance is never left open for a first-visitor claim.

On the first boot the bootstrap writes `/data/config.json` with mode 0600. On later boots an existing configuration is retained unchanged, including changes made through the upstream dashboard. Set a real persistent storage mount for `/data` when the hosting plan supports it; otherwise redeployment may restore only the original environment seed and lose subsequent configuration changes and history. Keep private off-platform backups.

The wrapper performs no NVIDIA API calls and does not change rate limiting or request forwarding. Streaming responses use SSE, not WebSocket. Verify the hosting platform's streaming behavior and its applicable API-gateway usage rules before depending on it.

## License and attribution

The upstream `nim-proxy` copyright and MIT license are retained in `LICENSE.upstream`. This small bootstrap wrapper is released under the same MIT license.
