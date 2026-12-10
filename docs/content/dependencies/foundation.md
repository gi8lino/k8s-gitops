# Foundation and Flux

Arrows point from prerequisite to dependent.

```mermaid
flowchart TD
    n0["cloudnative-pg-crds<br/>cnpg-plugin-barman-cloud-crds<br/>flux-controllers<br/>kube-prometheus-stack-crds"]:::foundation
    n1["cluster"]:::foundation
    n2["crds<br/>namespaces"]:::foundation
    n3["networkpolicies"]:::foundation
    n4["flux-runtime"]:::foundation
    n5["infra-cilium"]:::infra
    n6["infra-coredns"]:::infra
    n7["infra-envoy-gateway"]:::infra
    n8["infra-gateways"]:::infra
    n1 --> n2
    n5 --> n3
    n6 --> n3
    n7 --> n3
    n8 --> n4
    classDef foundation fill:#e2e8f0,stroke:#64748b,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
```
