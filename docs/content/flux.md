# Bootstrap Flux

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

6. Update `cluster/flux/vars/cluster-secrets.yaml` with SOPS and configure `cluster-settings.yaml`.
7. Apply `cluster-settings.yaml`

```bash
kubectl apply -f cluster/flux/vars/cluster-settings.yaml
```

8. Bootstrap the Flux controllers from the pinned upstream OCI artifact

The Flux CLI, `kubectl` and `yq` must be installed. The artifact version and digest are declared in `cluster/flux/repositories/oci/flux-manifests.yaml`. Application manifests continue to come from Git; no Flux Operator is used.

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
  --kustomization-file cluster/flux/bootstrap/flux/flux-controllers.yaml |
  kubectl apply --server-side --field-manager=kustomize-controller -f -

kubectl -n flux-system wait deployment --all \
  --for=condition=Available --timeout=5m
kubectl apply --server-side --field-manager=kustomize-controller -f cluster/flux/bootstrap/cluster.yaml
```

Flux fetches Git, decrypts SOPS secrets and applies the remaining manifests. Reuse the controller build command if the controllers need recovery.

## Flux controller upgrades

`OCIRepository/flux-manifests` selects the exact Flux tag **and digest**. `Kustomization/flux-controllers` applies that bundle with the local patches in `cluster/flux/bootstrap/flux/flux-controllers.yaml`. It uses `deletionPolicy: Orphan` so deleting the Kustomization does not uninstall Flux and its CRDs.

Renovate opens reviewed PRs for the pinned Flux tag and digest. Review release notes and render the candidate with the bootstrap command before merging.

## Reconcile

```sh
flux reconcile ks cluster -n flux-system --with-source
flux get ks -A
flux get hr -A
```
