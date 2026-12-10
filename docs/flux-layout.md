# Flux layout and ownership migration

Historical one-time migration procedure. Do not repeat on an already migrated cluster. Keep the original inventory snapshots until migration verification is complete.

The `infra`, `platform`, `apps` and `external` directories describe resource responsibility. They are not blanket readiness gates. Individual Flux owners are now declared under `cluster/flux/bootstrap/` and `cluster/flux/networkpolicies/flux.yaml`; aggregate resource kustomizations remain useful for offline builds but are not reconciled by a second owner.

- `infra`: Kubernetes networking, DNS, storage and controllers. The cert-manager, Cloudflare Operator and Envoy Gateway controller releases reconcile before their respective custom resource configurations.
- `platform`: shared Garage storage and bootstrap, Keycloak identity, K8up backup operator, observability and Renovate.
- `apps`: independently reconciled logical application stacks, including the databases, cache and backup schedules they own. GitLab and the media stack remain grouped; no Kubernetes namespace or resource name changes.
- `external`: SnapRAID route and tools/VPN server monitoring policies. MinIO is retired; the empty historical directory is not reconciled. Scrape configuration stays in the existing Prometheus HelmRelease.

The Cilium health check targets its HelmRelease so Hubble routes do not gate CNI readiness. Garage checks its HelmRelease and bootstrap Deployment; Keycloak checks its identity Deployment rather than unrelated Warden components. These checks do not prove S3 bucket provisioning or realm configuration. K8up checks its HelmRelease; monitoring is not a prerequisite for applications. Apps that require OIDC during startup depend on Keycloak. Global default-deny egress waits for Cilium, CoreDNS and the Envoy controller rather than all applications. Other application-specific policies are kept with their application.

All new owners keep SOPS and the existing post-build substitutions, a 20-minute interval, and pruning enabled. The existing stateful resource definitions and prune behavior are unchanged. Removing a stateful stack or PVC manifest can still delete resources; review data retention before doing so.

See [the dependency graph](dependencies/index.md).

## Current bootstrap layout

The root includes the grouped Flux definitions, but references only `flux.yaml` for namespaces, CRDs and global network policies. Their adjacent `kustomization.yaml` files contain resources managed by the independent owners and never include their own Flux definition. The four Flux controller policies remain root-owned. This layout changes paths only, not resource ownership or dependency edges.

## Existing cluster: migrate in two separate Git revisions

The commands below describe the original historical layout, before the bootstrap directory was consolidated. Do not run them against the current tree.

**Do not combine the following revisions.** Flux may garbage-collect an old inventory during a directory move or when its Kustomization is deleted. See [Flux's resource move procedure](https://fluxcd.io/flux/faq/#how-can-i-safely-move-resources-from-one-dir-to-another). Ensure the kubectl context is correct, the working tree is clean, backups are current, and the existing cluster and both old owners are healthy. Do not allow other changes to reconcile during this migration.

### 1. Disable garbage collection for the old owners

Extract only the preparation archive, from the repository root:

```bash
unzip -o ~/Downloads/k8s-gitops-flux-layout-prepare.zip
git add cluster/flux/config/apps.yaml cluster/flux/config/infra.yaml
git commit -m "chore(flux): disable pruning before ownership migration"
git push
flux reconcile kustomization cluster -n flux-system --with-source
flux reconcile kustomization infra -n flux-system
flux reconcile kustomization apps -n flux-system
kubectl -n flux-system get kustomizations apps infra \
  -o custom-columns=NAME:.metadata.name,PRUNE:.spec.prune,DELETE:.spec.deletionPolicy,GENERATION:.metadata.generation,OBSERVED:.status.observedGeneration
kubectl -n flux-system get kustomizations -o json > /tmp/gitops-flux-before.json
```

Both old objects must show `false`, `Orphan`, matching generation and observed generation, and Ready status for the preparation Git revision. Stop if this is not true. Root `cluster` pruning stays enabled so it can later remove the old Kustomization objects, which will orphan (not delete) their inventories.

### 2. Move resources and introduce independent owners

Run the migration-only directory move helper **before** extracting the final archive. It checks the live old owners, clean working tree and local safety settings. It performs only Git moves/removals, not cluster writes.

```bash
unzip -p ~/Downloads/k8s-gitops-flux-layout.zip hack/move_flux_layout.sh | bash
unzip -o ~/Downloads/k8s-gitops-flux-layout.zip
python3 hack/check_flux_dependencies.py --check
# Optional: run pre-commit and render individual paths with your normal tools.
git add -A
git diff --cached --check
git diff --cached --stat
git commit -m "refactor(flux): introduce platform and independent stack reconciliation"
git push
flux reconcile kustomization cluster -n flux-system --with-source
flux get kustomizations -n flux-system
```

The root applies the new owners and deletes the retired `apps` and `infra` Kustomizations. Their previously applied `deletionPolicy: Orphan` prevents resource deletion. New owners adopt the same resource identities, without changing HelmRelease names, namespaces, encrypted secrets or workloads. Allow dependencies to reconcile, inspect any NotReady status and reconcile individual owners where needed (e.g. `flux reconcile ks app-echo -n flux-system`). Do not manually delete workloads or remove finalizers to force ownership.

### 3. Verify the handoff

When all new owners are Ready at the same Git revision as the root:

```bash
kubectl -n flux-system get kustomizations -o json > /tmp/gitops-flux-after.json
python3 hack/check_flux_migration.py /tmp/gitops-flux-before.json /tmp/gitops-flux-after.json
flux tree kustomization app-echo -n flux-system
flux tree kustomization platform-keycloak -n flux-system
kubectl get pvc -A
kubectl get clusters.postgresql.cnpg.io -A
flux get helmreleases -A
task hack:check-selectors -- --strict
```

The inventory check verifies coverage of every previous resource ID, uniqueness across new owners, absence of the old owners and readiness at the applied root revision. It cannot prove actual connectivity, resource UIDs or data integrity; verify PVCs, database health, application routes and backups separately. Review any new resource IDs (for example, upstream generated resources).

### Rollback

Do not blindly revert the layout revision: the new owners have pruning enabled. If rollback is required, first commit `prune: false` and `deletionPolicy: Orphan` for all new owners that are being removed, reconcile the root and verify that those live settings are observed. Then restore the preparation revision's layout with the old owners still orphaning, reconcile and verify ownership. Only re-enable old-owner pruning after the old inventories have been verified.

## Fresh cluster

Use the existing [bootstrap procedure](flux.md) with the final directory layout; there are no old owners and no migration steps to run.

## Directory moves

For reference, the migration helper runs the following moves and removals.

```bash
mkdir -p cluster/platform/backup cluster/external
mkdir -p cluster/platform
git mv cluster/apps/garage cluster/platform/garage
mkdir -p cluster/platform
git mv cluster/apps/keycloak cluster/platform/keycloak
mkdir -p cluster/platform
git mv cluster/apps/renovate cluster/platform/renovate
mkdir -p cluster/platform/backup
git mv cluster/infra/k8up cluster/platform/backup/k8up
mkdir -p cluster/external
git mv cluster/apps/minio cluster/external/minio
mkdir -p cluster/external
git mv cluster/infra/observability/tools-server cluster/external/tools-server
mkdir -p cluster/external
git mv cluster/infra/observability/vpn-server cluster/external/vpn-server
mkdir -p cluster/platform
git mv cluster/infra/observability cluster/platform/observability
mkdir -p cluster/external
git mv cluster/infra/network/envoy-gateway/external-services cluster/external/snapraid
mkdir -p cluster/infra/cert-manager/controller
git mv cluster/infra/cert-manager/helmrelease.yaml cluster/infra/cert-manager/controller/helmrelease.yaml
mkdir -p cluster/infra/cert-manager/controller
git mv cluster/infra/cert-manager/networkpolicies cluster/infra/cert-manager/controller/networkpolicies
mkdir -p cluster/infra/cert-manager/config
git mv cluster/infra/cert-manager/certificate.yaml cluster/infra/cert-manager/config/certificate.yaml
mkdir -p cluster/infra/cert-manager/config
git mv cluster/infra/cert-manager/clusterissuer.yaml cluster/infra/cert-manager/config/clusterissuer.yaml
mkdir -p cluster/infra/cert-manager/config
git mv cluster/infra/cert-manager/prometheusrule.yaml cluster/infra/cert-manager/config/prometheusrule.yaml
mkdir -p cluster/infra/cert-manager/config
git mv cluster/infra/cert-manager/secret.yaml cluster/infra/cert-manager/config/secret.yaml
mkdir -p cluster/infra/cert-manager/config
git mv cluster/infra/cert-manager/secret.template cluster/infra/cert-manager/config/secret.template
mkdir -p cluster/infra/cloudflare-operator/controller
git mv cluster/infra/cloudflare-operator/helmrelease.yaml cluster/infra/cloudflare-operator/controller/helmrelease.yaml
mkdir -p cluster/infra/cloudflare-operator/controller
git mv cluster/infra/cloudflare-operator/networkpolicies cluster/infra/cloudflare-operator/controller/networkpolicies
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/account.yaml cluster/infra/cloudflare-operator/config/account.yaml
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/dnsrecord.yaml cluster/infra/cloudflare-operator/config/dnsrecord.yaml
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/ip.yaml cluster/infra/cloudflare-operator/config/ip.yaml
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/secret.yaml cluster/infra/cloudflare-operator/config/secret.yaml
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/secret.template cluster/infra/cloudflare-operator/config/secret.template
mkdir -p cluster/infra/cloudflare-operator/config
git mv cluster/infra/cloudflare-operator/zone.yaml cluster/infra/cloudflare-operator/config/zone.yaml
mkdir -p cluster/infra/network/envoy-gateway/controller
git mv cluster/infra/network/envoy-gateway/helmrelease.yaml cluster/infra/network/envoy-gateway/controller/helmrelease.yaml
mkdir -p cluster/infra/network/envoy-gateway/controller
git mv cluster/infra/network/envoy-gateway/networkpolicies cluster/infra/network/envoy-gateway/controller/networkpolicies
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/clienttrafficpolicy.yaml cluster/infra/network/envoy-gateway/config/clienttrafficpolicy.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/envoypatchpolicy.yaml cluster/infra/network/envoy-gateway/config/envoypatchpolicy.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/envoyproxy.yaml cluster/infra/network/envoy-gateway/config/envoyproxy.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/gateway-external.yaml cluster/infra/network/envoy-gateway/config/gateway-external.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/gateway-internal.yaml cluster/infra/network/envoy-gateway/config/gateway-internal.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/gatewayclass.yaml cluster/infra/network/envoy-gateway/config/gatewayclass.yaml
mkdir -p cluster/infra/network/envoy-gateway/config
git mv cluster/infra/network/envoy-gateway/redirect.yaml cluster/infra/network/envoy-gateway/config/redirect.yaml
git rm cluster/flux/config/apps.yaml cluster/flux/config/infra.yaml
```

## Namespace ownership follow-up

After completing the layout migration above, see [Namespace ownership migration](flux-namespaces.md). The root pruning requirement above applies to the original layout migration; the namespace follow-up temporarily disables root pruning in a separate Git revision.
