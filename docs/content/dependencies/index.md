# Dependencies

Arrows point from prerequisite to dependent (`spec.dependsOn`).

```mermaid
flowchart TD
    app["Applications"]
    cluster["Flux cluster"]
    crds["CRDs"]
    external["External integrations"]
    flux_runtime["Flux runtime"]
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
