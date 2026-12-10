# flux Directory

This directory contains Flux configuration and other manifests. The Flux
controllers themselves are reconciled from the pinned upstream OCI artifact at
`ghcr.io/fluxcd/flux-manifests`; application manifests remain Git-backed.

- `repositories/oci/flux-manifests.yaml` pins the controller bundle tag and digest.
- `bootstrap/flux-controllers.yaml` selects the existing four controllers and
  preserves their local patches. No Flux Operator is installed.
- Renovate updates the OCI tag and digest through reviewed PRs.
- See [bootstrap and recovery instructions](../../.github/docs/flux.md).

## Contents

- `config/` contains the Git source and Flux Kustomizations grouped into `infra`, `platform`, `apps`, and `external`.
- `bootstrap/` owns Flux controllers from the pinned OCI source.
- `repositories/`, `vars/` and `networkpolicies/` are owned by `cluster`.
- `../namespaces/` is owned by `namespaces`; Cilium and its downstream stacks wait for it. The Envoy webhook egress policy belongs to `flux-runtime`.
- `runtime/` is owned by `flux-runtime` and contains notifications and the GitHub receiver.
- `DEPENDENCIES.md` describes the dependency graph.

See the [layout and migration guide](../../.github/docs/flux-layout.md).
