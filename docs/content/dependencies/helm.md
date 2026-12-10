# HelmRelease dependencies

These are Helm controller ordering constraints. Kustomization dependencies are documented separately.

## cnpg-system

```mermaid
flowchart TD
    n0["cnpg-system/cloudnative-pg"]:::helm
    n1["cnpg-system/cnpg-plugin-barman-cloud"]:::helm
    n0 --> n1
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

## gitlab

```mermaid
flowchart TD
    n0["garage-backup/garage-backup"]:::helm
    n1["gitlab/gitlab-garage"]:::helm
    n2["gitlab/gitlab-valkey"]:::helm
    n3["gitlab/gitlab"]:::helm
    n0 --> n3
    n1 --> n3
    n2 --> n3
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

## network

```mermaid
flowchart TD
    n0["cert-manager/cert-manager"]:::helm
    n1["cilium/cilium"]:::helm
    n2["network/envoy-gateway"]:::helm
    n0 --> n2
    n1 --> n2
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

## observability

```mermaid
flowchart TD
    n0["network/envoy-gateway"]:::helm
    n1["observability/kube-prometheus-stack<br/>observability/prometheus-pushgateway"]:::helm
    n0 --> n1
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```
