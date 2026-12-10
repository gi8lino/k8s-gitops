# CRD aggregation

The `crds` Flux Kustomization still owns this directory. Actual CRD definitions and pinned upstream sources live alongside their controllers:

- [cert-manager](../../../infra/cert-manager/crds/)
- [cloudflare-operator](../../../infra/cloudflare-operator/crds/)
- [cloudnative-pg](../../../infra/cnpg-system/cnpg-operator/crds/)
- [cnpg-plugin-barman-cloud](../../../infra/cnpg-system/cnpg-plugin-barman-cloud/crds/)
- [envoy-gateway](../../../infra/network/envoy-gateway/crds/)
- [k8up](../../../platform/backup/k8up/crds/)
- [kube-prometheus-stack](../../../platform/observability/kube-prometheus-stack/crds/)

The aggregator references these directories as Kustomize bases. Controller and workload kustomizations intentionally do not include their `crds/` directories. The existing external Git-source owners for CloudNativePG, Barman Cloud and kube-prometheus-stack retain their resource names, source definitions and health checks. No ownership handoff is required for this directory-only move.

All four CRD-related Flux Kustomizations use `prune: false` and `deletionPolicy: Orphan` to protect CRDs and their custom resources from accidental garbage collection. Obsolete CRDs require deliberate cleanup after checking their custom resources, backups and downstream consumers.

Validate from the repository root:

```bash
kubectl kustomize cluster/flux/bootstrap/crds >/dev/null
task hack:check-flux-deps
```
