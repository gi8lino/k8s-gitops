# Flux

- `bootstrap/`: Flux Kustomizations and the namespace and CRD aggregations.
- `repositories/`: Helm, OCI and Git sources.
- `vars/`: shared substitutions and encrypted secrets.
- `networkpolicies/`: cluster default-deny and Flux controller policies.
- `runtime/`: notifications and webhook receiver.

Namespace and CRD owners have pruning disabled. Keep their resources out of the root aggregation; include only their `flux.yaml` definitions. The default-deny policy is reconciled by `networkpolicies`; the four Flux controller policies are owned by `cluster`.

[Bootstrap and recovery](../../docs/content/flux.md) · [Dependencies](../../docs/content/dependencies/index.md)
