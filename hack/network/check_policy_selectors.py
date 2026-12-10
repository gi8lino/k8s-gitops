#!/usr/bin/env python3
"""Check live network-policy selectors and Kubernetes Service dependencies."""

import argparse
import ipaddress
import json
import subprocess
import sys
from typing import Dict, Iterable, List, Optional, Tuple


NAMESPACE_KEYS = (
    "k8s:io.kubernetes.pod.namespace",
    "io.kubernetes.pod.namespace",
)
NAMESPACE_LABEL_PREFIX = "io.cilium.k8s.namespace.labels."
SERVICE_ACCOUNT_LABEL = "io.cilium.k8s.policy.serviceaccount"


def kubectl_get(kind: str) -> Dict:
    """Return ``kubectl get <kind> -A -o json`` or raise on any failure."""
    try:
        result = subprocess.run(
            ["kubectl", "get", kind, "-A", "-o", "json"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("kubectl was not found in PATH") from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or exc.stdout.strip() or "unknown kubectl error"
        raise RuntimeError(f"kubectl get {kind} failed: {detail}") from exc

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"kubectl get {kind} returned invalid JSON: {exc}") from exc

    if not isinstance(data.get("items"), list):
        raise RuntimeError(f"kubectl get {kind} returned JSON without an items list")
    return data


def load_pods() -> Dict[str, List[Dict]]:
    """Return all live pods keyed by namespace."""
    pods_by_ns: Dict[str, List[Dict]] = {}
    for item in kubectl_get("pods")["items"]:
        namespace = item.get("metadata", {}).get("namespace")
        if namespace:
            pods_by_ns.setdefault(namespace, []).append(item)
    return pods_by_ns


def load_namespace_labels() -> Dict[str, Dict[str, str]]:
    """Return namespace labels keyed by namespace name."""
    labels_by_ns: Dict[str, Dict[str, str]] = {}
    for item in kubectl_get("namespace")["items"]:
        metadata = item.get("metadata", {})
        name = metadata.get("name")
        if name:
            labels_by_ns[name] = metadata.get("labels", {}) or {}
    return labels_by_ns


def labels_match(selector: Optional[Dict], labels: Dict[str, str]) -> bool:
    """Implement Kubernetes LabelSelector matchLabels and matchExpressions."""
    if not selector:
        return True

    for key, value in (selector.get("matchLabels") or {}).items():
        if labels.get(key) != value:
            return False

    for requirement in selector.get("matchExpressions") or []:
        key = requirement.get("key")
        operator = requirement.get("operator")
        values = requirement.get("values") or []
        present = key in labels

        if operator == "In" and (not present or labels[key] not in values):
            return False
        if operator == "NotIn" and present and labels[key] in values:
            return False
        if operator == "Exists" and not present:
            return False
        if operator == "DoesNotExist" and present:
            return False
        if operator not in {"In", "NotIn", "Exists", "DoesNotExist"}:
            return False

    return True


def selector_keys(selector: Optional[Dict]) -> Iterable[str]:
    """Return all label keys referenced by a selector."""
    if not selector:
        return []
    keys = list((selector.get("matchLabels") or {}).keys())
    keys.extend(
        requirement.get("key")
        for requirement in selector.get("matchExpressions") or []
        if requirement.get("key")
    )
    return keys


def cilium_labels_for_pod(
    pod: Dict,
    namespace_labels: Dict[str, Dict[str, str]],
) -> Dict[str, str]:
    """Return the pod labels plus Cilium's namespace and service-account labels."""
    metadata = pod.get("metadata", {})
    namespace = metadata.get("namespace") or "default"
    labels = dict(metadata.get("labels", {}) or {})

    for key in NAMESPACE_KEYS:
        labels[key] = namespace
    for key, value in namespace_labels.get(namespace, {}).items():
        labels[f"{NAMESPACE_LABEL_PREFIX}{key}"] = value

    service_account = pod.get("spec", {}).get("serviceAccountName")
    if service_account:
        labels[SERVICE_ACCOUNT_LABEL] = service_account
    return labels


def normalize_cilium_selector(selector: Optional[Dict]) -> Dict:
    """Map explicit Kubernetes and any-source label prefixes to pod label keys."""
    def normalize_key(key: str) -> str:
        """Strip the recognized source prefix from a label key."""
        source, separator, name = key.partition(":")
        if separator and source in {"k8s", "any"}:
            return name
        return key

    selector = selector or {}
    return {
        "matchLabels": {
            normalize_key(key): value
            for key, value in (selector.get("matchLabels") or {}).items()
        },
        "matchExpressions": [
            {**requirement, "key": normalize_key(requirement["key"])}
            for requirement in selector.get("matchExpressions") or []
        ],
    }


def cilium_selector_matches(
    selector: Optional[Dict],
    default_namespace: str,
    pods_by_ns: Dict[str, List[Dict]],
    namespace_labels: Dict[str, Dict[str, str]],
    cluster_scoped: bool = False,
    subject: bool = False,
) -> bool:
    """Return whether a Cilium endpoint selector matches at least one pod."""
    selector = normalize_cilium_selector(selector)
    keys = set(selector_keys(selector))
    selects_namespaces = bool(keys.intersection(NAMESPACE_KEYS)) or any(
        key.startswith(NAMESPACE_LABEL_PREFIX) for key in keys
    )
    namespaces = [default_namespace]
    if cluster_scoped or (selects_namespaces and not subject):
        namespaces = sorted(pods_by_ns)

    return any(
        labels_match(selector, cilium_labels_for_pod(pod, namespace_labels))
        for namespace in namespaces
        for pod in pods_by_ns.get(namespace, [])
    )


def network_policy_peer_matches(
    peer: Dict,
    policy_namespace: str,
    pods_by_ns: Dict[str, List[Dict]],
    namespace_labels: Dict[str, Dict[str, str]],
) -> bool:
    """Return whether a Kubernetes NetworkPolicy peer matches a live pod."""
    pod_selector = peer.get("podSelector")
    namespace_selector = peer.get("namespaceSelector")
    if pod_selector is None and namespace_selector is None:
        return True

    if namespace_selector is None:
        namespaces = [policy_namespace]
    else:
        namespaces = [
            namespace
            for namespace, labels in namespace_labels.items()
            if labels_match(namespace_selector, labels)
        ]

    return any(
        labels_match(pod_selector, pod.get("metadata", {}).get("labels", {}) or {})
        for namespace in namespaces
        for pod in pods_by_ns.get(namespace, [])
    )


def describe_selector(selector: Optional[Dict]) -> str:
    """Render a selector or reference compactly for diagnostics."""
    return json.dumps(selector or {}, sort_keys=True, separators=(",", ":"))


# Diagnostics carry severity, policy identity, rule location and a readable message.
Diagnostic = Tuple[str, str, str, str]


def service_id(service: Dict) -> str:
    """Return a Service's namespace/name identity."""
    metadata = service["metadata"]
    return f"{metadata['namespace']}/{metadata['name']}"


def matching_services(reference: Dict, services: List[Dict]) -> List[Dict]:
    """Resolve a named Service or a selector over Service metadata labels."""
    named = reference.get("k8sService")
    selected = reference.get("k8sServiceSelector")
    if (named is None) == (selected is None):
        return []

    query = named if named is not None else selected
    namespace = query.get("namespace")
    candidates = [
        service for service in services
        if not namespace or service["metadata"]["namespace"] == namespace
    ]
    if named is not None:
        return [
            service for service in candidates
            if service["metadata"]["name"] == named.get("serviceName")
        ]

    selector = normalize_cilium_selector(selected.get("selector"))
    return [
        service for service in candidates
        if labels_match(selector, service["metadata"].get("labels") or {})
    ]


def matching_pods(service: Dict, pods_by_ns: Dict[str, List[Dict]]) -> List[Dict]:
    """Resolve a nonempty Service pod selector within its own namespace."""
    selector = service.get("spec", {}).get("selector") or {}
    if not selector:
        return []
    return [
        pod for pod in pods_by_ns.get(service["metadata"]["namespace"], [])
        if labels_match({"matchLabels": selector}, pod["metadata"].get("labels") or {})
    ]


def service_slices(service: Dict, slices: List[Dict]) -> List[Dict]:
    """Find EndpointSlices belonging to the Service, not just its namespace."""
    return [
        item for item in slices
        if item["metadata"]["namespace"] == service["metadata"]["namespace"]
        and (item["metadata"].get("labels") or {}).get("kubernetes.io/service-name")
        == service["metadata"]["name"]
    ]


def has_ip_backends(slices: List[Dict]) -> bool:
    """Return whether an EndpointSlice contains at least one IP backend."""
    for item in slices:
        if item.get("addressType") not in {"IPv4", "IPv6"}:
            continue
        for endpoint in item.get("endpoints") or []:
            for address in endpoint.get("addresses") or []:
                try:
                    ipaddress.ip_address(address)
                except ValueError:
                    continue
                return True
    return False


def pod_ports(pods: List[Dict]) -> List[Dict]:
    """Collect declared ports, including restartable init-container sidecars."""
    ports = []
    for pod in pods:
        spec = pod.get("spec", {})
        containers = list(spec.get("containers") or [])
        containers.extend(
            container for container in spec.get("initContainers") or []
            if container.get("restartPolicy") == "Always"
        )
        for container in containers:
            ports.extend(container.get("ports") or [])
    return ports


def backend_ports(service: Dict, pods: List[Dict], slices: List[Dict]) -> set:
    """Resolve Service target ports to (number, protocol, container-name) tuples."""
    declared = pod_ports(pods)
    result = set()
    selector = service.get("spec", {}).get("selector") or {}
    for port in service.get("spec", {}).get("ports") or []:
        protocol = port.get("protocol", "TCP")
        if not selector:
            # Selectorless Services use the ports defined by their EndpointSlices.
            for item in slices:
                for backend in item.get("ports") or []:
                    if (backend.get("name") or "") != (port.get("name") or ""):
                        continue
                    if backend.get("protocol", "TCP") != protocol:
                        continue
                    if backend.get("port") is not None:
                        result.add((backend["port"], protocol, None))
            continue

        target = port.get("targetPort", port["port"])
        if isinstance(target, int):
            result.add((target, protocol, None))
        for container_port in declared:
            if container_port.get("protocol", "TCP") != protocol:
                continue
            number = container_port.get("containerPort")
            name = container_port.get("name")
            if target == number or target == name:
                result.add((number, protocol, name))
    return result


def policy_port_matches(port: Dict, targets: set) -> bool:
    """Compare a Cilium destination port with resolved Service backend ports."""
    value = str(port.get("port", "0"))
    protocol = port.get("protocol", "ANY").upper() or "ANY"
    for number, target_protocol, name in targets:
        if protocol not in {"ANY", target_protocol}:
            continue
        if value.isdecimal():
            start = int(value)
            end = port.get("endPort") or start
            if start == 0 or start <= number <= end:
                return True
        if value == name:
            return True
    return False


def check_service_reference(
    reference: Dict,
    rule: Dict,
    services: List[Dict],
    pods_by_ns: Dict[str, List[Dict]],
    slices: List[Dict],
) -> List[Tuple[str, str]]:
    """Return severity/message pairs for a Service reference and its ports."""
    matches = matching_services(reference, services)
    if not matches:
        return [("ERROR", f"no matching Service: {describe_selector(reference)}")]

    findings = []
    query = reference.get("k8sService") or reference.get("k8sServiceSelector") or {}
    if not query.get("namespace"):
        findings.append(("WARN", "Service reference omits namespace and matches across namespaces"))

    ports = [port for entry in rule.get("toPorts") or [] for port in entry.get("ports") or []]
    if not ports or any(str(port.get("port", "0")) == "0" for port in ports):
        findings.append(("WARN", "Service reference has unrestricted destination ports"))

    for service in matches:
        identity = service_id(service)
        spec = service.get("spec", {})
        backends = service_slices(service, slices)
        pods = matching_pods(service, pods_by_ns)
        if spec.get("type") == "ExternalName":
            findings.append(("WARN", f"{identity}: ExternalName cannot be validated as a pod or IP backend; consider toFQDNs"))
            continue
        if spec.get("selector"):
            if not pods:
                findings.append(("ERROR", f"{identity}: Service selector matches zero pods: {describe_selector(spec['selector'])}"))
                continue
        elif not has_ip_backends(backends):
            findings.append(("ERROR", f"{identity}: selectorless Service has no IP backends in EndpointSlices"))
            continue

        targets = backend_ports(service, pods, backends)
        for port in ports:
            if str(port.get("port", "0")) == "0":
                continue
            if not policy_port_matches(port, targets):
                findings.append(("WARN", f"{identity}: policy port {describe_selector(port)} matches no resolved Service target port"))
    return findings


def policy_specs(policy: Dict):
    """Yield the singular spec and every entry of Cilium's plural specs field."""
    if policy.get("spec") is not None:
        yield "spec", policy["spec"]
    for index, spec in enumerate(policy.get("specs") or []):
        yield f"specs[{index}]", spec


def check_cilium_policy(
    policy: Dict,
    pods_by_ns: Dict[str, List[Dict]],
    namespace_labels: Dict[str, Dict[str, str]],
    services: List[Dict],
    slices: List[Dict],
) -> List[Diagnostic]:
    """Validate Cilium subject selectors, peer selectors and Service references."""
    metadata = policy["metadata"]
    namespace = metadata.get("namespace") or "default"
    cluster_scoped = policy.get("kind") == "CiliumClusterwideNetworkPolicy"
    policy_id = f"{policy.get('kind')}/{namespace}/{metadata['name']}"
    findings = []
    for prefix, spec in policy_specs(policy):
        selector = spec.get("endpointSelector")
        if selector is not None and not cilium_selector_matches(
            selector, namespace, pods_by_ns, namespace_labels, cluster_scoped, subject=True
        ):
            findings.append(("ERROR", policy_id, f"{prefix}.endpointSelector", f"zero matching pods: {describe_selector(selector)}"))

        directions = (
            ("ingress", "fromEndpoints"),
            ("ingressDeny", "fromEndpoints"),
            ("egress", "toEndpoints"),
            ("egressDeny", "toEndpoints"),
        )
        for direction, peer_key in directions:
            for index, rule in enumerate(spec.get(direction) or []):
                section = f"{prefix}.{direction}[{index}]"
                for peer in rule.get(peer_key) or []:
                    if not cilium_selector_matches(peer, namespace, pods_by_ns, namespace_labels, cluster_scoped):
                        findings.append(("ERROR", policy_id, f"{section}.{peer_key}", f"zero matching pods: {describe_selector(peer)}"))
                if direction == "egress":
                    for ref_index, reference in enumerate(rule.get("toServices") or []):
                        for severity, message in check_service_reference(reference, rule, services, pods_by_ns, slices):
                            findings.append((severity, policy_id, f"{section}.toServices[{ref_index}]", message))
    return findings


def check_network_policy(
    policy: Dict,
    pods_by_ns: Dict[str, List[Dict]],
    namespace_labels: Dict[str, Dict[str, str]],
) -> List[Diagnostic]:
    """Preserve Kubernetes NetworkPolicy subject and peer checks."""
    metadata = policy["metadata"]
    namespace = metadata.get("namespace") or "default"
    policy_id = f"NetworkPolicy/{namespace}/{metadata['name']}"
    spec = policy.get("spec") or {}
    findings = []
    selector = spec.get("podSelector")
    if not any(labels_match(selector, pod["metadata"].get("labels") or {}) for pod in pods_by_ns.get(namespace, [])):
        findings.append(("ERROR", policy_id, "spec.podSelector", f"zero matching pods: {describe_selector(selector)}"))

    for direction, peer_key in (("ingress", "from"), ("egress", "to")):
        for index, rule in enumerate(spec.get(direction) or []):
            for peer in rule.get(peer_key) or []:
                if not network_policy_peer_matches(peer, namespace, pods_by_ns, namespace_labels):
                    findings.append(("ERROR", policy_id, f"spec.{direction}[{index}].{peer_key}", f"zero matching pods: {describe_selector(peer)}"))
    return findings


def main() -> int:
    """Load the live cluster, report findings and return a meaningful exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="also fail on warnings")
    args = parser.parse_args()
    try:
        pods_by_ns = load_pods()
        namespace_labels = load_namespace_labels()
        services = kubectl_get("services")["items"]
        slices = kubectl_get("endpointslices.discovery.k8s.io")["items"]
        cilium_policies = kubectl_get("ciliumnetworkpolicy")["items"]
        clusterwide_policies = kubectl_get("ciliumclusterwidenetworkpolicy")["items"]
        network_policies = kubectl_get("networkpolicy")["items"]
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    findings = []
    for policy in [*cilium_policies, *clusterwide_policies]:
        findings.extend(check_cilium_policy(policy, pods_by_ns, namespace_labels, services, slices))
    for policy in network_policies:
        findings.extend(check_network_policy(policy, pods_by_ns, namespace_labels))

    for severity, policy_id, section, message in sorted(findings):
        print(f"{severity}: {policy_id} :: {section} => {message}")
    errors = sum(finding[0] == "ERROR" for finding in findings)
    warnings = sum(finding[0] == "WARN" for finding in findings)
    print(f"Checked {len(cilium_policies) + len(clusterwide_policies) + len(network_policies)} policies: {errors} error(s), {warnings} warning(s).")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
