# Infrastructure

Only direct dependencies of this layer are shown. External prerequisites are included for context.

```mermaid
flowchart TD
    n0["flux-system/crds"]:::foundation
    n1["flux-system/namespaces"]:::foundation
    n2["flux-system/infra-cilium"]:::infra
    n3["flux-system/infra-certificates"]:::infra
    n4["flux-system/infra-envoy-gateway"]:::infra
    n5["flux-system/infra-gateways"]:::infra
    n6["flux-system/infra-coredns"]:::infra
    n7["flux-system/infra-cert-manager"]:::infra
    n8["flux-system/infra-cloudflare-operator"]:::infra
    n9["flux-system/infra-cnpg"]:::infra
    n10["flux-system/infra-intel-gpu-plugin"]:::infra
    n11["flux-system/infra-metrics-server"]:::infra
    n12["flux-system/infra-reloader"]:::infra
    n13["flux-system/infra-storage"]:::infra
    n14["flux-system/infra-cloudflare-config"]:::infra
    n15["flux-system/infra-barman-cloud"]:::infra
    n2 --> n10
    n6 --> n10
    n2 --> n11
    n6 --> n11
    n2 --> n12
    n6 --> n12
    n2 --> n13
    n6 --> n13
    n8 --> n14
    n9 --> n15
    n0 --> n2
    n1 --> n2
    n7 --> n3
    n2 --> n4
    n6 --> n4
    n7 --> n4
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

### Direct edges

- `flux-system/infra-barman-cloud` -> `flux-system/infra-cnpg`
- `flux-system/infra-cert-manager` -> `flux-system/infra-cilium`
- `flux-system/infra-cert-manager` -> `flux-system/infra-coredns`
- `flux-system/infra-certificates` -> `flux-system/infra-cert-manager`
- `flux-system/infra-cilium` -> `flux-system/crds`
- `flux-system/infra-cilium` -> `flux-system/namespaces`
- `flux-system/infra-cloudflare-config` -> `flux-system/infra-cloudflare-operator`
- `flux-system/infra-cloudflare-operator` -> `flux-system/infra-cilium`
- `flux-system/infra-cloudflare-operator` -> `flux-system/infra-coredns`
- `flux-system/infra-cnpg` -> `flux-system/infra-cilium`
- `flux-system/infra-cnpg` -> `flux-system/infra-coredns`
- `flux-system/infra-coredns` -> `flux-system/infra-cilium`
- `flux-system/infra-envoy-gateway` -> `flux-system/infra-cert-manager`
- `flux-system/infra-envoy-gateway` -> `flux-system/infra-cilium`
- `flux-system/infra-envoy-gateway` -> `flux-system/infra-coredns`
- `flux-system/infra-gateways` -> `flux-system/infra-certificates`
- `flux-system/infra-gateways` -> `flux-system/infra-envoy-gateway`
- `flux-system/infra-intel-gpu-plugin` -> `flux-system/infra-cilium`
- `flux-system/infra-intel-gpu-plugin` -> `flux-system/infra-coredns`
- `flux-system/infra-metrics-server` -> `flux-system/infra-cilium`
- `flux-system/infra-metrics-server` -> `flux-system/infra-coredns`
- `flux-system/infra-reloader` -> `flux-system/infra-cilium`
- `flux-system/infra-reloader` -> `flux-system/infra-coredns`
- `flux-system/infra-storage` -> `flux-system/infra-cilium`
- `flux-system/infra-storage` -> `flux-system/infra-coredns`
