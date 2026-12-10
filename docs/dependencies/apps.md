# Applications

Only direct dependencies of this layer are shown. External prerequisites are included for context.

```mermaid
flowchart TD
    n0["flux-system/app-gitlab"]:::app
    n1["flux-system/app-nextcloud"]:::app
    n2["flux-system/app-echo"]:::app
    n3["flux-system/app-kumbuka"]:::app
    n4["flux-system/app-motus"]:::app
    n5["flux-system/app-debug"]:::app
    n6["flux-system/app-healthchecks"]:::app
    n7["flux-system/app-media"]:::app
    n8["flux-system/app-filebrowser"]:::app
    n9["flux-system/infra-barman-cloud"]:::infra
    n10["flux-system/infra-gateways"]:::infra
    n11["flux-system/infra-storage"]:::infra
    n12["flux-system/platform-garage"]:::platform
    n13["flux-system/platform-keycloak"]:::platform
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n9 --> n0
    n10 --> n1
    n11 --> n1
    n12 --> n1
    n9 --> n1
    n10 --> n2
    n11 --> n2
    n12 --> n2
    n13 --> n2
    n9 --> n2
    n10 --> n3
    n11 --> n3
    n12 --> n3
    n13 --> n3
    n9 --> n3
    n10 --> n4
    n11 --> n4
    n12 --> n4
    n13 --> n4
    n9 --> n4
    n10 --> n5
    n10 --> n6
    n11 --> n6
    n10 --> n7
    n11 --> n7
    n10 --> n8
    n11 --> n8
    n13 --> n8
    classDef app fill:#f3e8ff,stroke:#7e22ce,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
    classDef platform fill:#dcfce7,stroke:#15803d,color:#172033
```

### Direct edges

- `flux-system/app-debug` -> `flux-system/infra-gateways`
- `flux-system/app-echo` -> `flux-system/infra-barman-cloud`
- `flux-system/app-echo` -> `flux-system/infra-gateways`
- `flux-system/app-echo` -> `flux-system/infra-storage`
- `flux-system/app-echo` -> `flux-system/platform-garage`
- `flux-system/app-echo` -> `flux-system/platform-keycloak`
- `flux-system/app-filebrowser` -> `flux-system/infra-gateways`
- `flux-system/app-filebrowser` -> `flux-system/infra-storage`
- `flux-system/app-filebrowser` -> `flux-system/platform-keycloak`
- `flux-system/app-gitlab` -> `flux-system/infra-barman-cloud`
- `flux-system/app-gitlab` -> `flux-system/infra-gateways`
- `flux-system/app-gitlab` -> `flux-system/infra-storage`
- `flux-system/app-gitlab` -> `flux-system/platform-garage`
- `flux-system/app-healthchecks` -> `flux-system/infra-gateways`
- `flux-system/app-healthchecks` -> `flux-system/infra-storage`
- `flux-system/app-kumbuka` -> `flux-system/infra-barman-cloud`
- `flux-system/app-kumbuka` -> `flux-system/infra-gateways`
- `flux-system/app-kumbuka` -> `flux-system/infra-storage`
- `flux-system/app-kumbuka` -> `flux-system/platform-garage`
- `flux-system/app-kumbuka` -> `flux-system/platform-keycloak`
- `flux-system/app-media` -> `flux-system/infra-gateways`
- `flux-system/app-media` -> `flux-system/infra-storage`
- `flux-system/app-motus` -> `flux-system/infra-barman-cloud`
- `flux-system/app-motus` -> `flux-system/infra-gateways`
- `flux-system/app-motus` -> `flux-system/infra-storage`
- `flux-system/app-motus` -> `flux-system/platform-garage`
- `flux-system/app-motus` -> `flux-system/platform-keycloak`
- `flux-system/app-nextcloud` -> `flux-system/infra-barman-cloud`
- `flux-system/app-nextcloud` -> `flux-system/infra-gateways`
- `flux-system/app-nextcloud` -> `flux-system/infra-storage`
- `flux-system/app-nextcloud` -> `flux-system/platform-garage`
