#!/usr/bin/env bash
# One-time directory moves for the Flux ownership migration. No cluster writes.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Commit or stash local changes before migrating." >&2
  exit 1
fi
# Verify the old Kustomizations have adopted the safe deletion settings.
kubectl -n flux-system get kustomizations.kustomize.toolkit.fluxcd.io apps infra -o json |
python3 -c '
import json, sys
items = json.load(sys.stdin)["items"]
assert {i["metadata"]["name"] for i in items} == {"apps", "infra"}, "missing old owner"
for i in items:
    name = i["metadata"]["name"]
    spec, status = i["spec"], i.get("status", {})
    assert spec.get("prune") is False and spec.get("deletionPolicy") == "Orphan", f"{name}: pruning is not disabled"
    assert status.get("observedGeneration") == i["metadata"]["generation"], f"{name}: new generation not observed"
    assert any(c.get("type") == "Ready" and c.get("status") == "True" for c in status.get("conditions", [])), f"{name}: not Ready"
    assert status.get("inventory", {}).get("entries"), f"{name}: no inventory"
'
for owner in apps infra; do
  grep -q '^  prune: false$' "cluster/flux/config/$owner.yaml"
  grep -q '^  deletionPolicy: Orphan$' "cluster/flux/config/$owner.yaml"
done
# Refuse pre-existing destination paths (including an already-extracted archive).
test ! -e cluster/platform/garage
test ! -e cluster/platform/keycloak
test ! -e cluster/platform/renovate
test ! -e cluster/platform/backup/k8up
test ! -e cluster/external/minio
test ! -e cluster/external/tools-server
test ! -e cluster/external/vpn-server
test ! -e cluster/platform/observability
test ! -e cluster/external/snapraid
test ! -e cluster/infra/cert-manager/controller/helmrelease.yaml
test ! -e cluster/infra/cert-manager/controller/networkpolicies
test ! -e cluster/infra/cert-manager/config/certificate.yaml
test ! -e cluster/infra/cert-manager/config/clusterissuer.yaml
test ! -e cluster/infra/cert-manager/config/prometheusrule.yaml
test ! -e cluster/infra/cert-manager/config/secret.yaml
test ! -e cluster/infra/cert-manager/config/secret.template
test ! -e cluster/infra/cloudflare-operator/controller/helmrelease.yaml
test ! -e cluster/infra/cloudflare-operator/controller/networkpolicies
test ! -e cluster/infra/cloudflare-operator/config/account.yaml
test ! -e cluster/infra/cloudflare-operator/config/dnsrecord.yaml
test ! -e cluster/infra/cloudflare-operator/config/ip.yaml
test ! -e cluster/infra/cloudflare-operator/config/secret.yaml
test ! -e cluster/infra/cloudflare-operator/config/secret.template
test ! -e cluster/infra/cloudflare-operator/config/zone.yaml
test ! -e cluster/infra/network/envoy-gateway/controller/helmrelease.yaml
test ! -e cluster/infra/network/envoy-gateway/controller/networkpolicies
test ! -e cluster/infra/network/envoy-gateway/config/clienttrafficpolicy.yaml
test ! -e cluster/infra/network/envoy-gateway/config/envoypatchpolicy.yaml
test ! -e cluster/infra/network/envoy-gateway/config/envoyproxy.yaml
test ! -e cluster/infra/network/envoy-gateway/config/gateway-external.yaml
test ! -e cluster/infra/network/envoy-gateway/config/gateway-internal.yaml
test ! -e cluster/infra/network/envoy-gateway/config/gatewayclass.yaml
test ! -e cluster/infra/network/envoy-gateway/config/redirect.yaml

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
