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

8. Bootstrap cluster

````bash
kubectl apply --kustomize=./cluster/flux
```:w
````
