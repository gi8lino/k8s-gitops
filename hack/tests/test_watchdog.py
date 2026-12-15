"""Check that Watchdog heartbeats are delivered to both Echo instances only."""
from pathlib import Path
import unittest
import yaml


class WatchdogTest(unittest.TestCase):
    def test_watchdog_is_first_terminal_route(self):
        path = Path(__file__).resolve(
        ).parents[2] / "cluster/platform/observability/kube-prometheus-stack/helmrelease.yaml"
        config = yaml.safe_load(path.read_text())[
            "spec"]["values"]["alertmanager"]["config"]
        route = config["route"]["routes"][0]
        self.assertEqual(route["matchers"], ["alertname = Watchdog"])
        self.assertEqual(route["receiver"], "prometheus-watchdog")
        self.assertFalse(route.get("continue", False))
        self.assertEqual(route["repeat_interval"], "15m")
        receivers = {receiver["name"]                     : receiver for receiver in config["receivers"]}
        webhooks = receivers[route["receiver"]]["webhook_configs"]
        self.assertCountEqual([webhook["url"] for webhook in webhooks], [
            "http://echo.echo.svc.cluster.local:8082/ping/prometheus-watchdog",
            "https://echo.tools.${BASE_DOMAIN}/ping/prometheus-watchdog",
        ])
        self.assertTrue(all(not webhook["send_resolved"]
                        for webhook in webhooks))
        self.assertNotIn("slack_configs", receivers[route["receiver"]])
