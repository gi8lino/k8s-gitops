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

- **vars** contains all `Secret` and `ConfigMap` manifests
- **config** contains Flux manifests
- **repositories** contains all `HelmRepository` and `kustomizations` for Flux
- **namespaces** contains all `Namespace` manifests
- **networkpolicies** containsi `CiliumNetworkPolicy` manifests for Flux
- **notifications** contains all manifests to configure Slack and GitHub notifications for Flux
- **webhook** contains all manifests to configure GitHub webhook to Flux
- **crds.yaml** contains all `CustomResourceDefinition` manifests
- **apps.yaml** contains all `Kustomization` manifests
- **networkpolicies.yaml** contains all `CiliumClusterwideNetworkPolicy` manifests for the cluster
