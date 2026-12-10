# External integrations

Arrows point from prerequisite to dependent.

```mermaid
flowchart TD
    n0["external-tools-server<br/>external-vpn-server"]:::external
    n1["external-snapraid"]:::external
    n2["infra-cilium"]:::infra
    n3["infra-gateways"]:::infra
    n2 --> n0
    n3 --> n1
    classDef external fill:#ffedd5,stroke:#c2410c,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
```
