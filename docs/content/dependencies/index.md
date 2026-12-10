# Dependencies

Generated from Flux manifests by `task hack:check-flux-deps`.

Arrows point from prerequisites to dependents. These graphs show explicit `spec.dependsOn` relationships, not ownership, traffic, or implicit application dependencies. A resource can appear on multiple pages as a prerequisite.

- Kustomizations: 40
- HelmReleases: 26
- Kustomization dependencies: 74
- HelmRelease dependencies: 8

```mermaid
flowchart TD
    app["Applications"]
    cluster["Flux cluster"]
    crds["CRDs"]
    external["External integrations"]
    flux_runtime["Flux runtime"]
    independent["Independent Flux / upstream CRD owners"]
    infra["Infrastructure"]
    namespaces["Namespaces"]
    networkpolicies["Cluster network policies"]
    platform["Platform"]
    infra --> app
    platform --> app
    cluster --> crds
    infra --> external
    infra --> flux_runtime
    crds --> infra
    namespaces --> infra
    cluster --> namespaces
    infra --> networkpolicies
    infra --> platform
```

- [Foundation and Flux](foundation.md)
- [Infrastructure](infra.md)
- [Platform](platform.md)
- [Applications](apps.md)
- [External integrations](external.md)
- [HelmRelease dependencies](helm.md)
