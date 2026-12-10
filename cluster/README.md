# cluster Directory

Flux reconciles the paths declared in `flux/config/`. The top-level resource
aggregates are for local builds, not additional Flux owners.

- **flux** — bootstrap, sources, configuration and variables
- **namespaces** — independently provisioned, prune-protected workload namespaces
- **crds** — API extensions
- **infra** — fundamental Kubernetes components
- **platform** — shared identity, backup, storage and operations
- **apps** — application stacks
- **external** — external system integrations
- **networkpolicies** — global Cilium policy

See [dependencies](flux/DEPENDENCIES.md) and the [layout guide](../.github/docs/flux-layout.md).
