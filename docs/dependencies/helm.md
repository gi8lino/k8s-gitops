# HelmRelease dependencies

These are Helm controller ordering constraints. Kustomization dependencies are documented separately.

## cert-manager

No explicit HelmRelease dependencies: `cert-manager`.

## cilium

No explicit HelmRelease dependencies: `cilium`.

## cloudflare-operator

No explicit HelmRelease dependencies: `cloudflare-operator`.

## cnpg-system

```mermaid
flowchart TD
    n0["cnpg-system/cloudnative-pg"]:::helm
    n1["cnpg-system/cnpg-plugin-barman-cloud"]:::helm
    n0 --> n1
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

### Direct edges

- `cnpg-system/cnpg-plugin-barman-cloud` -> `cnpg-system/cloudnative-pg`

## garage-backup

No explicit HelmRelease dependencies: `garage-backup`.

## gitlab

```mermaid
flowchart TD
    n0["garage-backup/garage-backup"]:::helm
    n1["gitlab/gitlab-garage"]:::helm
    n2["gitlab/gitlab-runner"]:::helm
    n3["gitlab/gitlab-valkey"]:::helm
    n4["gitlab/gitlab"]:::helm
    n0 --> n4
    n1 --> n4
    n3 --> n4
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

### Direct edges

- `gitlab/gitlab` -> `garage-backup/garage-backup`
- `gitlab/gitlab` -> `gitlab/gitlab-garage`
- `gitlab/gitlab` -> `gitlab/gitlab-valkey`

## k8up

No explicit HelmRelease dependencies: `k8up`.

## kube-system

No explicit HelmRelease dependencies: `coredns`, `metrics-server`.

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

### Direct edges

- `network/envoy-gateway` -> `cert-manager/cert-manager`
- `network/envoy-gateway` -> `cilium/cilium`

## nextcloud

No explicit HelmRelease dependencies: `nextcloud-valkey`.

## observability

```mermaid
flowchart TD
    n0["network/envoy-gateway"]:::helm
    n1["observability/kube-ephemeral-container-exporter"]:::helm
    n2["observability/prometheus-blackbox-exporter"]:::helm
    n3["observability/prometheus-smartctl-exporter"]:::helm
    n4["observability/kube-prometheus-stack"]:::helm
    n5["observability/prometheus-pushgateway"]:::helm
    n0 --> n4
    n0 --> n5
    classDef helm fill:#e0f2fe,stroke:#0369a1,color:#172033
```

### Direct edges

- `observability/kube-prometheus-stack` -> `network/envoy-gateway`
- `observability/prometheus-pushgateway` -> `network/envoy-gateway`

## reloader

No explicit HelmRelease dependencies: `reloader`.

## renovate

No explicit HelmRelease dependencies: `renovate-valkey`.

## storage-system

No explicit HelmRelease dependencies: `backup`, `hdd`, `nvme`, `ssd`.
