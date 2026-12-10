# Monitoring rule tests

Run `bash hack/monitoring/test_rules.sh` with Prometheus 3.x `promtool` and Mike Farah's `yq`. Set `PROMTOOL` to override the binary path.

Set `monitoring.gitops/backup-max-age-seconds` on each backup schedule. The rules alert on missing successful backups, stuck backup objects and missing blackbox targets.
