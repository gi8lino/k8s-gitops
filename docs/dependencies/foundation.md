# Foundation and Flux

Only direct dependencies of this layer are shown. External prerequisites are included for context.

```mermaid
flowchart TD
    n0["flux-system/cloudnative-pg-crds"]:::foundation
    n1["flux-system/cluster"]:::foundation
    n2["flux-system/cnpg-plugin-barman-cloud-crds"]:::foundation
    n3["flux-system/flux-controllers"]:::foundation
    n4["flux-system/kube-prometheus-stack-crds"]:::foundation
    n5["flux-system/crds"]:::foundation
    n6["flux-system/namespaces"]:::foundation
    n7["flux-system/networkpolicies"]:::foundation
    n8["flux-system/flux-runtime"]:::foundation
    n9["flux-system/infra-cilium"]:::infra
    n10["flux-system/infra-coredns"]:::infra
    n11["flux-system/infra-envoy-gateway"]:::infra
    n12["flux-system/infra-gateways"]:::infra
    n1 --> n5
    n1 --> n6
    n10 --> n7
    n11 --> n7
    n9 --> n7
    n12 --> n8
    classDef foundation fill:#e2e8f0,stroke:#64748b,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
```

### Direct edges

- `flux-system/crds` -> `flux-system/cluster`
- `flux-system/flux-runtime` -> `flux-system/infra-gateways`
- `flux-system/namespaces` -> `flux-system/cluster`
- `flux-system/networkpolicies` -> `flux-system/infra-cilium`
- `flux-system/networkpolicies` -> `flux-system/infra-coredns`
- `flux-system/networkpolicies` -> `flux-system/infra-envoy-gateway`
