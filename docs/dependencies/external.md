# External integrations

Only direct dependencies of this layer are shown. External prerequisites are included for context.

```mermaid
flowchart TD
    n0["flux-system/external-tools-server"]:::external
    n1["flux-system/external-vpn-server"]:::external
    n2["flux-system/external-snapraid"]:::external
    n3["flux-system/infra-cilium"]:::infra
    n4["flux-system/infra-gateways"]:::infra
    n3 --> n0
    n3 --> n1
    n4 --> n2
    classDef external fill:#ffedd5,stroke:#c2410c,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
```

### Direct edges

- `flux-system/external-snapraid` -> `flux-system/infra-gateways`
- `flux-system/external-tools-server` -> `flux-system/infra-cilium`
- `flux-system/external-vpn-server` -> `flux-system/infra-cilium`
