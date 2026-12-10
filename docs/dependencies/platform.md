# Platform

Only direct dependencies of this layer are shown. External prerequisites are included for context.

```mermaid
flowchart TD
    n0["flux-system/infra-barman-cloud"]:::infra
    n1["flux-system/infra-gateways"]:::infra
    n2["flux-system/infra-storage"]:::infra
    n3["flux-system/platform-keycloak"]:::platform
    n4["flux-system/platform-observability"]:::platform
    n5["flux-system/platform-garage"]:::platform
    n6["flux-system/platform-renovate"]:::platform
    n7["flux-system/platform-k8up"]:::platform
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n5 --> n3
    n1 --> n4
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n5 --> n7
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
    classDef platform fill:#dcfce7,stroke:#15803d,color:#172033
```

### Direct edges

- `flux-system/platform-garage` -> `flux-system/infra-storage`
- `flux-system/platform-k8up` -> `flux-system/platform-garage`
- `flux-system/platform-keycloak` -> `flux-system/infra-barman-cloud`
- `flux-system/platform-keycloak` -> `flux-system/infra-gateways`
- `flux-system/platform-keycloak` -> `flux-system/infra-storage`
- `flux-system/platform-keycloak` -> `flux-system/platform-garage`
- `flux-system/platform-observability` -> `flux-system/infra-gateways`
- `flux-system/platform-observability` -> `flux-system/infra-storage`
- `flux-system/platform-renovate` -> `flux-system/infra-storage`
