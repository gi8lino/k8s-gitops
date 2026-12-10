# Applications

Arrows point from prerequisite to dependent.

```mermaid
flowchart TD
    n0["app-gitlab<br/>app-nextcloud"]:::app
    n1["app-echo<br/>app-kumbuka<br/>app-motus"]:::app
    n2["app-debug"]:::app
    n3["app-healthchecks<br/>app-media"]:::app
    n4["app-filebrowser"]:::app
    n5["infra-barman-cloud"]:::infra
    n6["infra-gateways"]:::infra
    n7["infra-storage"]:::infra
    n8["platform-garage"]:::platform
    n9["platform-keycloak"]:::platform
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n5 --> n1
    n6 --> n1
    n7 --> n1
    n8 --> n1
    n9 --> n1
    n6 --> n2
    n6 --> n3
    n7 --> n3
    n6 --> n4
    n7 --> n4
    n9 --> n4
    classDef app fill:#f3e8ff,stroke:#7e22ce,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
    classDef platform fill:#dcfce7,stroke:#15803d,color:#172033
```
