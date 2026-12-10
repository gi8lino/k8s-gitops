# :wrench:&nbsp; Initial Deployment

1. Install [K3s](https://k3s.io)
2. Install [cilium](https://docs.cilium.io/en/stable/gettingstarted/k8s-install-default)
3. Create `flux-system` namespace

```bash
kubectl create namespace flux-system
```

4. Create the GitHub SSH secret for Flux

```bash
flux create secret git cluster-git-auth \
  --namespace=flux-system \
  --url=ssh://git@github.com/gi8lino/k8s-gitops.git \
  --ssh-key-algorithm=ecdsa \
  --ssh-ecdsa-curve=p384
```

Add the public key printed by Flux as a read-only [deploy key for this repository](https://github.com/gi8lino/k8s-gitops/settings/keys).

5. Add the Flux GPG key in-order for Flux to decrypt SOPS secrets

```bash
gpg --export-secret-keys --armor "${FLUX_KEY_FP}" |
kubectl create secret generic sops-gpg \
    --namespace=flux-system \
    --from-file=sops.asc=/dev/stdin
```

6. Update `cluster-secrets.yaml` with your settings
7. Apply `cluster-settings.yaml`

```bash
kubectl apply -f cluster/flux/vars/cluster-settings.yaml
```

8. Bootstrap the Flux controllers from the pinned upstream OCI artifact

The Flux CLI, `kubectl` and `yq` must be installed. The artifact version and digest
are declared in `cluster/flux/repositories/oci/flux-manifests.yaml`. Application
manifests continue to come from Git; no Flux Operator is used.

```bash
set -euo pipefail

FLUX_ARTIFACT=$(yq -r '.spec.url + "@" + .spec.ref.digest' \
  cluster/flux/repositories/oci/flux-manifests.yaml)
FLUX_BOOTSTRAP_DIR=$(mktemp -d)
trap 'rm -rf "$FLUX_BOOTSTRAP_DIR"' EXIT

flux pull artifact "$FLUX_ARTIFACT" --output "$FLUX_BOOTSTRAP_DIR"
flux build kustomization flux-controllers \
  --dry-run \
  --path "$FLUX_BOOTSTRAP_DIR" \
  --kustomization-file cluster/flux/bootstrap/flux-controllers.yaml |
  kubectl apply --server-side --field-manager=kustomize-controller -f -

kubectl -n flux-system wait deployment --all \
  --for=condition=Available --timeout=5m
kubectl apply --server-side --field-manager=kustomize-controller -k cluster/flux
```

The build applies the same component selection, network policy removal,
controller concurrency/API limits, memory limits, in-memory Kustomize storage and
Helm OOM settings used during normal OCI reconciliation. This procedure also
recovers the controllers if they cannot reconcile their own installation.

## Flux controller upgrades

`OCIRepository/flux-manifests` selects the exact Flux tag **and digest**.
`Kustomization/flux-controllers` applies that bundle with the local patches in
`cluster/flux/bootstrap/flux-controllers.yaml`. It uses `deletionPolicy: Orphan`
so deleting the Kustomization does not uninstall Flux and its CRDs.

Renovate's built-in Flux manager scans `cluster/flux/repositories/oci/` and opens
PRs updating the tag and digest together. The bundle has an explicit
`automerge: false` rule. Review the upstream release notes and render the candidate
with the bootstrap build command before merging. The generated upstream
`gotk-components.yaml` is downloaded temporarily, never committed to this repo.

## Moving controller ownership from the old bootstrap

For an existing installation, follow the [Flux resource move procedure](https://fluxcd.io/flux/faq/#how-can-i-safely-move-resources-from-one-dir-to-another):

1. Commit `spec.prune: false` for `Kustomization/cluster` and reconcile it. Verify
   that the live object has pruning disabled before proceeding.
2. Replace the generated bootstrap manifests with the OCI source and patched
   `flux-controllers` Kustomization. Reconcile `cluster`, then wait for both the
   OCI source and `flux-controllers` to be Ready.
3. Verify that `cluster` no longer inventories the controller resources and that
   `flux-controllers` owns all of them. Restore `cluster.spec.prune: true` in Git
   and reconcile again.

Do not combine these steps into one unobserved reconciliation: pruning the old
inventory before the new owner adopts it can remove Flux itself.

## Repository layout migration

For the split into independent infra, platform, application and external
Kustomizations on an existing cluster, follow the [staged layout migration](flux-layout.md).

## Namespace provisioning

The `namespaces` Kustomization now provisions workload namespaces independently.
For an existing installation moving from root-owned namespaces, follow the
[namespace ownership migration](flux-namespaces.md). The Flux bootstrap namespace
is still created manually as described above.
