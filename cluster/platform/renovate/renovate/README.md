# Renovate

The CronJob uses GitLab autodiscovery and loads credentials and host rules from the encrypted `renovate-config` Secret. GitHub credentials are also needed for release lookups and the GitHub-hosted presets. Grant only the permissions needed to read dependencies and create branches and merge requests in the managed repositories.

See [maintenance](../../../../docs/content/maintenance.md#renovate) for manual execution and config validation.
