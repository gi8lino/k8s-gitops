# Infrastructure

Arrows point from prerequisite to dependent.

```mermaid
flowchart TD
    n0["crds"]:::foundation
    n1["namespaces"]:::foundation
    n2["infra-cilium"]:::infra
    n3["infra-certificates"]:::infra
    n4["infra-envoy-gateway"]:::infra
    n5["infra-gateways"]:::infra
    n6["infra-coredns"]:::infra
    n7["infra-intel-gpu-plugin<br/>infra-metrics-server<br/>infra-reloader<br/>infra-storage"]:::infra
    n8["infra-cert-manager"]:::infra
    n9["infra-cloudflare-operator"]:::infra
    n10["infra-cnpg"]:::infra
    n11["infra-cloudflare-config"]:::infra
    n12["infra-barman-cloud"]:::infra
    n2 --> n10
    n6 --> n10
    n9 --> n11
    n10 --> n12
    n0 --> n2
    n1 --> n2
    n8 --> n3
    n2 --> n4
    n6 --> n4
    n8 --> n4
    n3 --> n5
    n4 --> n5
    n2 --> n6
    n2 --> n7
    n6 --> n7
    n2 --> n8
    n6 --> n8
    n2 --> n9
    n6 --> n9
    classDef foundation fill:#e2e8f0,stroke:#64748b,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
```
