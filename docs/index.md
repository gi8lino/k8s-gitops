# k8s-gitops

Documentation for the K3s homelab managed by Flux.

- [Architecture](architecture.md): identity, networking and DNS.
- [Initial deployment](flux.md): bootstrap Flux and restore controllers.
- [GnuPG and SOPS](gpg.md): encrypted secrets.
- [Pre-commit hooks](precommit.md): local validation.
- [Network policies](networkpolicies.md): Cilium conventions and validation.
- [Dependencies](dependencies/index.md): focused Flux reconciliation graphs.
- [Maintenance](maintenance.md): useful operational commands.
- [Layout migration](flux-layout.md) and [namespace migration](flux-namespaces.md): historical ownership handoffs.
