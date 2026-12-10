#!/usr/bin/env python3
"""Verify namespace ownership and UID preservation after the Flux namespace move."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

NAMESPACE_DIR = Path(__file__).resolve().parents[1] / "cluster/namespaces"
RETIRED_OWNERS = ("apps", "infra")
WEBHOOK_ID = "network_envoy-gateway-egress-flux-webhook-receiver_cilium.io_CiliumNetworkPolicy"


def live(*args):
    """Read Kubernetes resources without making changes."""
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], text=True))


def index(snapshot):
    """Index a Kubernetes list by resource name."""
    return {item["metadata"]["name"]: item for item in snapshot["items"]}


def inventory(item):
    """Return resource IDs recorded by a Flux owner."""
    return {e["id"] for e in item.get("status", {}).get("inventory", {}).get("entries", [])}


def ready(item, revision):
    """Require readiness at the current generation and expected revision."""
    status = item.get("status", {})
    return (bool(revision) and status.get("lastAppliedRevision") == revision
            and status.get("observedGeneration") == item["metadata"].get("generation")
            and any(c.get("type") == "Ready" and c.get("status") == "True"
                    for c in status.get("conditions", [])))


def verify(names, before_ks, before_ns, after_ks, after_ns, policy, combined_layout=False):
    """Check both inventories, live ownership labels and unchanged namespace UIDs."""
    errors = []
    root_before = before_ks.get("cluster", {})
    root = after_ks.get("cluster", {})
    owner = after_ks.get("namespaces", {})
    runtime = after_ks.get("flux-runtime", {})
    rev = root.get("status", {}).get("lastAppliedRevision")
    for name, item in (("cluster", root), ("namespaces", owner), ("flux-runtime", runtime)):
        if not item or not ready(item, rev):
            errors.append(f"{name}: not Ready at the current root revision")
    if root_before.get("spec", {}).get("prune") is not False or root.get("spec", {}).get("prune") is not False:
        errors.append("Root pruning must be disabled in both snapshots")
    if owner.get("spec", {}).get("prune") is not False or owner.get("spec", {}).get("deletionPolicy") != "Orphan":
        errors.append("Namespace owner is not protected from pruning/deletion")
    expected = {f"_{name}__Namespace" for name in names}
    moved = expected | {WEBHOOK_ID}
    if not moved <= inventory(root_before):
        errors.append(f"Old root inventory missing: {sorted(moved - inventory(root_before))}")
    if expected != inventory(owner):
        errors.append("Namespace inventory differs from the expected manifest set")
    if WEBHOOK_ID not in inventory(runtime):
        errors.append("Webhook network policy is missing from flux-runtime inventory")
    retired = set()
    if combined_layout:
        for name in RETIRED_OWNERS:
            old = before_ks.get(name, {})
            spec = old.get("spec", {})
            resource_id = f"flux-system_{name}_kustomize.toolkit.fluxcd.io_Kustomization"
            if resource_id not in inventory(root_before) or spec.get("prune") is not False or spec.get("deletionPolicy") != "Orphan":
                errors.append(f"{name}: missing old owner or unsafe old deletion settings")
            elif name in after_ks or resource_id in inventory(root):
                errors.append(f"{name}: retired owner still present")
            else:
                retired.add(resource_id)
    missing = inventory(root_before) - moved - retired - inventory(root)
    if missing:
        errors.append(f"Unrelated resources disappeared from root inventory: {sorted(missing)}")
    for name, item in after_ks.items():
        allowed = expected if name == "namespaces" else {WEBHOOK_ID} if name == "flux-runtime" else set()
        overlap = inventory(item) & (moved - allowed)
        if overlap:
            errors.append(f"{name}: unexpected inventory ownership {sorted(overlap)}")
    for name in sorted(names):
        old = before_ns.get(name, {}).get("metadata", {})
        new = after_ns.get(name, {}).get("metadata", {})
        labels = new.get("labels", {})
        if not old.get("uid") or old["uid"] != new.get("uid"):
            errors.append(f"{name}: missing or changed UID")
        if new.get("deletionTimestamp") or after_ns.get(name, {}).get("status", {}).get("phase") != "Active":
            errors.append(f"{name}: namespace is not Active")
        if labels.get("kustomize.toolkit.fluxcd.io/name") != "namespaces" or labels.get("kustomize.toolkit.fluxcd.io/namespace") != "flux-system":
            errors.append(f"{name}: incorrect live Flux ownership")
        if new.get("annotations", {}).get("kustomize.toolkit.fluxcd.io/prune") != "disabled":
            errors.append(f"{name}: missing prune protection annotation")
        if old.get("labels", {}).get("k8up") != labels.get("k8up"):
            errors.append(f"{name}: backup label changed")
    labels = policy.get("metadata", {}).get("labels", {})
    if labels.get("kustomize.toolkit.fluxcd.io/name") != "flux-runtime" or labels.get("kustomize.toolkit.fluxcd.io/namespace") != "flux-system":
        errors.append("Webhook policy: incorrect live Flux ownership")
    return errors


def main():
    """Compare saved before snapshots with the current kubectl context."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_kustomizations", type=Path)
    parser.add_argument("before_namespaces", type=Path)
    parser.add_argument("--combined-layout", action="store_true",
                        help="Also verify retirement of the old apps and infra owners")
    args = parser.parse_args()
    try:
        names = {p.stem for p in NAMESPACE_DIR.glob("*/*.yaml") if p.name != "kustomization.yaml"}
        if not names:
            raise ValueError("No namespace manifests found")
        errors = verify(names, index(json.loads(args.before_kustomizations.read_text())),
                        index(json.loads(args.before_namespaces.read_text())),
                        index(live("-n", "flux-system", "get", "kustomizations.kustomize.toolkit.fluxcd.io")),
                        index(live("get", "namespaces")),
                        live("-n", "network", "get", "ciliumnetworkpolicy", "envoy-gateway-egress-flux-webhook-receiver"),
                        combined_layout=args.combined_layout)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if not errors:
        print(f"Verified {len(names)} namespace UIDs, ownership, and webhook policy handoff.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
