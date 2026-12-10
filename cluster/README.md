# cluster Directory

Flux reconciles the paths declared in `flux/bootstrap/` and `flux/networkpolicies/flux.yaml`. Workload aggregates are for local builds, not additional Flux owners.

- **flux** — orchestration, namespaces, CRD aggregation, global network policies, artifact sources and shared variables
- **infra** — fundamental Kubernetes components
- **platform** — shared identity, backup, storage and operations
- **apps** — application stacks
- **external** — external system integrations

See [dependencies](../docs/dependencies/index.md) and the [layout guide](../docs/flux-layout.md).
