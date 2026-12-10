# GPG and SOPS

## Create a Flux key

```sh
export GPG_TTY=$(tty)
export FLUX_KEY_NAME=k3s

gpg --batch --full-generate-key <<EOF
%no-protection
Key-Type: 1
Key-Length: 4096
Subkey-Type: 1
Subkey-Length: 4096
Expire-Date: 0
Name-Real: ${FLUX_KEY_NAME}
EOF

gpg --list-secret-keys --with-fingerprint "$FLUX_KEY_NAME"
```

Set `FLUX_KEY_FP` to the displayed fingerprint. Update `.sops.yaml` with that fingerprint, export the private key to a secure backup, and [install it in Flux](flux.md).

## Edit secrets

```sh
sops cluster/flux/vars/cluster-secrets.yaml
sops --encrypt --in-place path/to/secret.yaml
```

Commit encrypted files only. Never commit the private key or decrypted secrets.
