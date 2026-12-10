# flux Directory

Flux orchestration is centralized here. The Flux controllers themselves are reconciled from the pinned upstream OCI artifact at `ghcr.io/fluxcd/flux-manifests`; application manifests remain Git-backed.

- `bootstrap/cluster.yaml` declares the root Git source and Kustomization.
- `bootstrap/{apps,infra,platform,external}/` declares independent stack Kustomizations.
- `bootstrap/flux/` declares `flux-controllers` and `flux-runtime`. The former retains the existing four-controller installation and local patches.
- `bootstrap/namespaces/` contains flat namespace manifests owned by `namespaces`; `bootstrap/crds/` aggregates CRDs and external CRD sources owned by `crds`. The root includes only their `flux.yaml` definitions.
- `networkpolicies/` contains the global default-deny policy owned by `networkpolicies`, plus the four Flux controller policies owned by `cluster`. The root references the controller policy files explicitly; the directory kustomization includes only the default-deny policy.
- `repositories/` and `vars/` are owned by `cluster`. Renovate updates the pinned OCI tag and digest through reviewed PRs.
- `runtime/` is owned by `flux-runtime` and contains notifications, the GitHub receiver and its Envoy egress policy.

See [bootstrap and recovery instructions](../../docs/flux.md), [dependencies](../../docs/dependencies/index.md) and the [layout guide](../../docs/flux-layout.md).
