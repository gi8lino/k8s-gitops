"""Test network-policy checks without accessing a Kubernetes cluster."""
import importlib.util
import io
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "network" / "check_policy_selectors.py"
MODULE_SPEC = importlib.util.spec_from_file_location("check_policy_selectors", SCRIPT)
checker = importlib.util.module_from_spec(MODULE_SPEC)
MODULE_SPEC.loader.exec_module(checker)


def service(namespace="media", name="sabnzbd", selector=None, labels=None, ports=None):
    """Build a representative Service fixture."""
    return {
        "metadata": {"namespace": namespace, "name": name, "labels": labels or {}},
        "spec": {"selector": {"app": "sabnzbd"} if selector is None else selector,
                 "ports": ports if ports is not None else [{"port": 80, "targetPort": "http"}]},
    }


def pod(namespace="media", labels=None, ports=None):
    """Build a representative Pod fixture."""
    return {"metadata": {"namespace": namespace, "labels": labels or {"app": "sabnzbd"}},
            "spec": {"containers": [{"ports": ports if ports is not None else [{"name": "http", "containerPort": 8080}]}]}}


def reference(name="sabnzbd", namespace="media"):
    """Build a named Service reference."""
    return {"k8sService": {"serviceName": name, "namespace": namespace}}


def rule(port="8080", protocol="TCP"):
    """Build a policy port restriction."""
    return {"toPorts": [{"ports": [{"port": port, "protocol": protocol}]}]}


def endpoint_slice(namespace="media", name="sabnzbd", addresses=None):
    """Build a selectorless Service's EndpointSlice."""
    return {"metadata": {"namespace": namespace, "labels": {"kubernetes.io/service-name": name}},
            "addressType": "IPv4", "endpoints": [{"addresses": addresses if addresses is not None else ["192.0.2.10"]}],
            "ports": [{"name": "http", "port": 8080, "protocol": "TCP"}]}


class ServiceTests(unittest.TestCase):
    def check(self, ref=None, egress=None, services=None, pods=None, slices=None):
        return checker.check_service_reference(
            ref if ref is not None else reference(),
            egress if egress is not None else rule(),
            services if services is not None else [service()],
            pods if pods is not None else {"media": [pod()]},
            slices or [],
        )

    def test_named_target_port(self):
        self.assertEqual(self.check(), [])

    def test_numeric_target_port_without_container_declaration(self):
        self.assertEqual(self.check(services=[service(ports=[{"port": 80, "targetPort": 8080}])], pods={"media": [pod(ports=[])]}), [])

    def test_default_target_port(self):
        self.assertEqual(self.check(services=[service(ports=[{"port": 8080}])]), [])

    def test_service_frontend_port_is_not_backend_port(self):
        self.assertEqual(self.check(egress=rule("80"))[0][0], "WARN")

    def test_named_policy_port(self):
        self.assertEqual(self.check(egress=rule("http")), [])

    def test_protocol_mismatch(self):
        self.assertEqual(self.check(egress=rule(protocol="UDP"))[0][0], "WARN")

    def test_port_range(self):
        egress = rule("8000")
        egress["toPorts"][0]["ports"][0]["endPort"] = 8100
        self.assertEqual(self.check(egress=egress), [])

    def test_any_protocol(self):
        self.assertEqual(self.check(egress=rule(protocol="ANY")), [])

    def test_missing_service(self):
        self.assertEqual(self.check(ref=reference(name="missing"))[0][0], "ERROR")

    def test_wrong_namespace(self):
        self.assertEqual(self.check(ref=reference(namespace="default"))[0][0], "ERROR")

    def test_selector_matches_metadata_not_pods(self):
        ref = {"k8sServiceSelector": {"namespace": "media", "selector": {"matchLabels": {"app": "sabnzbd"}}}}
        self.assertEqual(self.check(ref=ref)[0][0], "ERROR")
        self.assertEqual(self.check(ref=ref, services=[service(labels={"app": "sabnzbd"})]), [])

    def test_service_selector_expressions(self):
        ref = {"k8sServiceSelector": {"namespace": "media", "selector": {"matchExpressions": [{"key": "tier", "operator": "In", "values": ["backend"]}]}}}
        self.assertEqual(self.check(ref=ref, services=[service(labels={"tier": "backend"})]), [])

    def test_namespace_omission_matches_across_namespaces(self):
        findings = self.check(ref=reference(namespace=""), services=[service(namespace="other")], pods={"other": [pod(namespace="other")]})
        self.assertEqual(len(findings), 1)
        self.assertIn("across namespaces", findings[0][1])

    def test_no_matching_pods(self):
        self.assertEqual(self.check(pods={"other": [pod(namespace="other")]} )[0][0], "ERROR")

    def test_selectorless_ip_backends(self):
        svc = service(selector={}, ports=[{"name": "http", "port": 80}])
        self.assertEqual(self.check(services=[svc], pods={}, slices=[endpoint_slice()]), [])
        self.assertEqual(self.check(services=[svc], pods={}, slices=[endpoint_slice(namespace="other")])[0][0], "ERROR")
        self.assertEqual(self.check(services=[svc], pods={}, slices=[endpoint_slice(addresses=[])])[0][0], "ERROR")

    def test_external_name(self):
        svc = service(selector={})
        svc["spec"]["type"] = "ExternalName"
        self.assertEqual(self.check(services=[svc])[0][0], "WARN")

    def test_no_ports(self):
        self.assertIn("unrestricted", self.check(egress={})[0][1])

    def test_wildcard_port(self):
        self.assertIn("unrestricted", self.check(egress=rule("0"))[0][1])

    def test_unresolved_named_target(self):
        self.assertEqual(self.check(pods={"media": [pod(ports=[])]})[0][0], "WARN")


class PolicyTests(unittest.TestCase):
    def test_cilium_prefixed_labels(self):
        self.assertTrue(checker.cilium_selector_matches({"matchLabels": {"k8s:app": "sabnzbd", "k8s:io.kubernetes.pod.namespace": "media"}}, "other", {"media": [pod()]}, {}))

    def test_subject_stays_in_policy_namespace(self):
        self.assertFalse(checker.cilium_selector_matches({"matchLabels": {"k8s:io.kubernetes.pod.namespace": "media"}}, "other", {"media": [pod()]}, {}, subject=True))

    def test_plural_specs_and_deny_peers(self):
        policy = {"kind": "CiliumNetworkPolicy", "metadata": {"name": "test", "namespace": "media"}, "specs": [{"endpointSelector": {}, "egress": [{"toServices": [reference(name="missing")]}], "ingressDeny": [{"fromEndpoints": [{"matchLabels": {"app": "missing"}}]}]}]}
        findings = checker.check_cilium_policy(policy, {"media": [pod()]}, {}, [], [])
        self.assertEqual(len(findings), 2)
        self.assertIn("specs[0].egress[0].toServices[0]", [finding[2] for finding in findings])

    def test_kubernetes_network_policy(self):
        policy = {"metadata": {"name": "test", "namespace": "media"}, "spec": {"podSelector": {}, "egress": [{"to": [{"podSelector": {"matchLabels": {"app": "missing"}}}]}]}}
        self.assertEqual(len(checker.check_network_policy(policy, {"media": [pod()]}, {})), 1)

    def test_cli_exit_codes(self):
        policy = {"kind": "CiliumNetworkPolicy", "metadata": {"name": "test", "namespace": "media"}, "spec": {"endpointSelector": {}, "egress": [{"toServices": [reference()], **rule("80")}]}}
        data = {"pods": [pod()], "namespace": [], "services": [service()], "endpointslices.discovery.k8s.io": [], "ciliumnetworkpolicy": [policy], "ciliumclusterwidenetworkpolicy": [], "networkpolicy": []}
        with patch.object(checker, "kubectl_get", side_effect=lambda kind: {"items": data[kind]}), redirect_stdout(io.StringIO()):
            with patch("sys.argv", [str(SCRIPT)]):
                self.assertEqual(checker.main(), 0)
            with patch("sys.argv", [str(SCRIPT), "--strict"]):
                self.assertEqual(checker.main(), 1)
            data["services"] = []
            with patch("sys.argv", [str(SCRIPT)]):
                self.assertEqual(checker.main(), 1)
        with patch.object(checker, "kubectl_get", side_effect=RuntimeError("forbidden")), patch("sys.argv", [str(SCRIPT)]), redirect_stderr(io.StringIO()):
            self.assertEqual(checker.main(), 2)


if __name__ == "__main__":
    unittest.main()
