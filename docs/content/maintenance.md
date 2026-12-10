# Maintenance

Run commands from the repository root with the intended kubectl context. `task --list` lists the maintained tasks; simple CLI aliases have been removed.

## Validation and documentation

```sh
task hack:check-flux-deps
task hack:check-selectors -- --strict
task hack:test
task hack:test-monitoring
task hack:renovate-app-scopes
task docs:build
task docs:serve
```

Python dependencies are installed in `.venv` automatically. Monitoring rule tests require `promtool` and `yq`. The documentation uses `kumbuka-cli` v0.22.1 or a compatible release on PATH. GitHub Pages builds only `docs/`, not the cluster manifests. Set Settings → Pages → Source to GitHub Actions.

## Flux

```sh
flux get ks -A
flux get hr -A
flux get all -A --status-selector ready=false
flux reconcile ks cluster -n flux-system --with-source
```

## GitLab

```sh
task gitlab:checks
task gitlab:backup
task gitlab:mirror
```

Manual registry garbage collection was removed from Task because it requires a deliberate maintenance procedure that prevents concurrent registry writes.

## Other maintenance

The scripts in `hack/` remain available for explicit use. Avoid running a recursive Kustomization generator across the cluster: aggregate CRD bases and Flux ownership boundaries are intentional. To manually trigger Renovate, first ensure no job is running, then use `kubectl -n renovate create job --from=cronjob/renovate manual-renovate-$(date +%s)`. Do not delete its Valkey pod as part of a normal run.

```sh
pre-commit install
pre-commit run --all-files
bash hack/cleanup_k8up_jobs.sh --help
python3 hack/cleanup_cri_images.py --help
bash hack/generate_secret_templates.sh --help
bash hack/list_helmrelease_namespaces.sh
bash hack/update_slack_helmrelease_alert.sh --help
```

## Watchdog

Alertmanager delivers the firing `Watchdog` alert to both Echo instances through one terminal receiver every 15 minutes. Resolved notifications do not ping the signals, and the Watchdog does not fall through to Slack. Verify that both Echo signals accept POST, have a schedule and grace period larger than the expected notification interval, and show recent pings.
