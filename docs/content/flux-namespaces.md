# Namespace ownership migration

Historical one-time migration procedure. Do not repeat on an already migrated cluster. Keep the original inventory snapshots until migration verification is complete. The paths in the historical commands refer to the pre-consolidation layout. In the current tree, the root definition is `cluster/flux/bootstrap/cluster.yaml` and the namespace owner and manifests are in `cluster/flux/bootstrap/namespaces/`.

Complete the earlier [layout migration](flux-layout.md) first. This follow-up moves 22 namespaces out of the root Flux inventory. The new `namespaces` owner has `prune: false` and `deletionPolicy: Orphan`, and each Namespace has the prune-disabled annotation. The root's pruning is disabled temporarily, then restored only after ownership and UID verification.

The root previously applied a webhook egress policy in the `network` namespace. Move it to `flux-runtime` so the root can reconcile on a fresh installation before workload namespaces exist. No policy spec or resource name changes. The Cilium Kustomization now depends on both CRDs and namespaces; all downstream stack owners inherit that ordering. CRDs remain independent of namespaces.

## 1. Disable root pruning

Confirm the kubectl context, take current backups and start with a clean Git working tree. Run from the project root (macOS `sed` syntax):

```bash
sed -i '' 's/^  prune: true$/  prune: false/' cluster/flux/config/cluster.yaml
git add cluster/flux/config/cluster.yaml
git commit -m "chore(flux): disable root pruning for namespace migration"
git push
flux reconcile ks cluster -n flux-system --with-source
kubectl -n flux-system get ks cluster -o custom-columns=PRUNE:.spec.prune,GENERATION:.metadata.generation,OBSERVED:.status.observedGeneration
```

Stop unless pruning is false and generation equals observedGeneration, and `cluster` is Ready at the preparation revision. Keep other Git changes out of the migration. Save the inventories and namespace UIDs:

```bash
kubectl -n flux-system get kustomizations -o json > /tmp/gitops-ns-before-ks.json
kubectl get namespaces -o json > /tmp/gitops-ns-before-ns.json
```

## 2. Move files and extract the ZIP

```bash
mkdir -p cluster/namespaces/{apps,infra,platform}
for ns in debug echo filebrowser gitlab healthchecks kumbuka media motus nextcloud; do
  git mv "cluster/flux/namespaces/$ns.yaml" cluster/namespaces/apps/
done
for ns in cert-manager cilium cloudflare-operator cnpg-system network reloader storage-system syncflaer; do
  git mv "cluster/flux/namespaces/$ns.yaml" cluster/namespaces/infra/
done
for ns in garage-backup k8up keycloak observability renovate; do
  git mv "cluster/flux/namespaces/$ns.yaml" cluster/namespaces/platform/
done
git rm cluster/flux/namespaces/kustomization.yaml
git mv cluster/flux/networkpolicies/envoy-gateway-egress-flux-webhook-receiver.yaml cluster/flux/runtime/webhook/github/
unzip -o ~/Downloads/k8s-gitops-namespaces.zip
```

The archive leaves root pruning disabled. Inspect the diff and render the new namespace and root Kustomize paths before committing:

```bash
kubectl kustomize cluster/namespaces
kubectl kustomize cluster/flux >/dev/null
python3 hack/check_flux_dependencies.py --check
git add -A
git diff --cached --check
git diff --cached --stat
git commit -m "refactor(flux): manage namespaces independently"
git push
flux reconcile ks cluster -n flux-system --with-source
flux reconcile ks namespaces -n flux-system
flux get ks -n flux-system
```

Wait for the dependency chain and `flux-runtime` to become Ready, then run:

```bash
flux reconcile ks flux-runtime -n flux-system
python3 hack/check_namespace_migration.py /tmp/gitops-ns-before-ks.json /tmp/gitops-ns-before-ns.json
```

Do not restore root pruning if this verification fails. Check the root, namespace and runtime inventories, namespace UIDs and live ownership labels. The namespace annotation protects against future accidental Flux pruning but cannot protect against manual deletion. This does not verify app connectivity.

## 3. Restore root pruning

Only after successful verification:

```bash
sed -i '' 's/^  prune: false$/  prune: true/' cluster/flux/config/cluster.yaml
git add cluster/flux/config/cluster.yaml
git commit -m "chore(flux): restore root pruning after namespace migration"
git push
flux reconcile ks cluster -n flux-system --with-source
flux get ks -n flux-system
```

The namespace owner remains permanently prune-disabled. Do not revert the move without another controlled ownership transfer. If a rollback is necessary, first disable pruning on `flux-runtime` and reconcile it before moving its webhook policy back; leave root and namespace pruning disabled throughout the handoff. Verify inventory ownership and UIDs before restoring pruning on either root or runtime. Do not delete namespaces or force resource replacement.

## Combined layout and namespace migration

If the old `apps` and `infra` owners were retired in the same migration, use the original snapshots and verify both transfers before restoring root pruning. Do not remove inventory entries manually from the before snapshots.

```bash
kubectl -n flux-system get ks -o json > /tmp/gitops-flux-after.json
python3 hack/check_flux_migration.py /tmp/gitops-flux-before.json /tmp/gitops-flux-after.json
python3 hack/check_namespace_migration.py --combined-layout \
  /tmp/gitops-ns-before-ks.json /tmp/gitops-ns-before-ns.json
```

All owners must be Ready at the same root revision. If a new Git revision arrives during reconciliation, wait for the root and all its dependent owners to converge and take a fresh snapshot. Do not weaken the revision check.
