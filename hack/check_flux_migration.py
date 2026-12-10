#!/usr/bin/env python3
"""Compare live Flux resource inventories before and after the layout migration."""

import argparse
import json
import sys
from collections import Counter

EXPECTED = (
    'app-debug',
    'app-echo',
    'app-filebrowser',
    'app-gitlab',
    'app-healthchecks',
    'app-kumbuka',
    'app-media',
    'app-motus',
    'app-nextcloud',
    'external-snapraid',
    'external-tools-server',
    'external-vpn-server',
    'infra-barman-cloud',
    'infra-cert-manager',
    'infra-certificates',
    'infra-cilium',
    'infra-cloudflare-config',
    'infra-cloudflare-operator',
    'infra-cnpg',
    'infra-coredns',
    'infra-envoy-gateway',
    'infra-gateways',
    'infra-intel-gpu-plugin',
    'infra-metrics-server',
    'infra-reloader',
    'infra-storage',
    'platform-garage',
    'platform-k8up',
    'platform-keycloak',
    'platform-observability',
    'platform-renovate',
)


def read_items(path):
    """Index Kustomizations in a kubectl JSON snapshot by name."""
    with open(path, encoding="utf-8") as stream:
        return {i["metadata"]["name"]: i for i in json.load(stream)["items"]}


def inventory(item):
    """Return the resource IDs currently inventoried by one Kustomization."""
    return [e["id"] for e in item.get("status", {}).get("inventory", {}).get("entries", [])]


def ready(item):
    """Check whether the current generation has been observed and is Ready."""
    status = item.get("status", {})
    return status.get("observedGeneration") == item["metadata"]["generation"] and any(
        c.get("type") == "Ready" and c.get("status") == "True"
        for c in status.get("conditions", [])
    )


def compare(before, after):
    """Report missing, duplicated or unready owners and resource IDs."""
    errors = []
    old = Counter()
    new = Counter()
    for name in ("apps", "infra"):
        item = before.get(name)
        if not item:
            errors.append(f"Missing old owner in before snapshot: {name}")
            continue
        spec = item["spec"]
        if spec.get("prune") is not False or spec.get("deletionPolicy") != "Orphan":
            errors.append(f"Old owner did not have safe pruning settings: {name}")
        if not ready(item) or not inventory(item):
            errors.append(f"Old owner not Ready or inventory missing: {name}")
        old.update(inventory(item))
        if name in after:
            errors.append(f"Retired owner still present: {name}")
    # New owners should all have applied the same revision as the root.
    root = after.get("cluster", {})
    revision = root.get("status", {}).get("lastAppliedRevision")
    if not revision or not root or not ready(root):
        errors.append("Root Kustomization is not Ready at an applied revision")
    for name in EXPECTED:
        item = after.get(name)
        if not item:
            errors.append(f"Missing new owner: {name}")
            continue
        if not ready(item) or item.get("status", {}).get("lastAppliedRevision") != revision:
            status = item.get("status", {})
            errors.append(f"New owner not Ready at root revision: {name} "
                          f"(applied={status.get('lastAppliedRevision')}, expected={revision}, "
                          f"generation={item['metadata']['generation']}, "
                          f"observed={status.get('observedGeneration')}, ready={ready(item)})")
        new.update(inventory(item))
    for resource, count in old.items():
        if count != 1:
            errors.append(f"Old inventory has duplicate ownership: {resource}")
        if resource not in new:
            errors.append(f"Missing from new inventories: {resource}")
    for resource, count in new.items():
        if count != 1:
            errors.append(f"Duplicate new ownership: {resource}")
    # Also catch overlap with Kustomizations outside the split.
    for name, item in after.items():
        if name not in EXPECTED:
            for resource in set(inventory(item)) & new.keys():
                errors.append(f"Overlapping owner {name}: {resource}")
    for resource in sorted(new.keys() - old.keys()):
        print(f"INFO: new inventory resource (review): {resource}")
    print(f"Compared {len(old)} old and {len(new)} new resource IDs.")
    return errors


def main():
    """Compare two saved kubectl snapshots and fail if ownership is incomplete."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()
    errors = compare(read_items(args.before), read_items(args.after))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
