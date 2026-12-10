# Maintenance

## Checks

```sh
task deps
task test
task network -- --strict
bash hack/monitoring/test_rules.sh
```

Monitoring tests require `promtool` and Mike Farah's `yq`. Check your kubectl context before running live commands.

## GitLab

```sh
for check in gitlab:git:fsck gitlab:git:checksum_projects gitlab:artifacts:check gitlab:ci_secure_files:check gitlab:lfs:check gitlab:uploads:check gitlab:doctor:secrets; do
  kubectl -n gitlab exec -i deployment/gitlab-toolbox -c toolbox -- gitlab-rake "$check"
done
kubectl -n gitlab create job --from=cronjob/gitlab-toolbox-backup manual-backup-$(date +%s)
```

## Renovate

Check that no Renovate Job is running before starting another.

```sh
kubectl -n renovate create job --from=cronjob/renovate manual-renovate-$(date +%s)
docker run --rm -v "$PWD:/repo" -w /repo --entrypoint renovate-config-validator renovate/renovate:45.25.3 .github/renovate.json5
```

## Node and backup cleanup

```sh
python3 hack/maintenance/cleanup_cri_images.py --help
bash hack/maintenance/cleanup_k8up_jobs.sh --help
```

Image cleanup defaults to a dry run. K8up cleanup deletes Jobs and removes finalizers from terminating backup pods; run it only for stuck Jobs.

## Watchdog

Alertmanager posts a heartbeat every 15 minutes to `/ping/prometheus-watchdog` on both Echo instances. Both signals must accept POST and allow enough grace for delayed notifications.

## Documentation

Install `kumbuka-cli`, then run `task docs:serve` or `task docs:build`. GitHub Pages uses the `docs/site` build output.
