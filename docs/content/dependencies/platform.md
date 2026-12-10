# Platform

Arrows point from prerequisite to dependent.

```mermaid
flowchart TD
    n0["infra-barman-cloud"]:::infra
    n1["infra-gateways"]:::infra
    n2["infra-storage"]:::infra
    n3["platform-keycloak"]:::platform
    n4["platform-observability"]:::platform
    n5["platform-renovate"]:::platform
    n6["platform-garage"]:::platform
    n7["platform-k8up"]:::platform
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n6 --> n3
    n1 --> n4
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n6 --> n7
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
    classDef platform fill:#dcfce7,stroke:#15803d,color:#172033
```
