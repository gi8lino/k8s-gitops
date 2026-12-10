# GitLab backups

Application backups use `gitlab-backups` in `garage-backup`; restores use `gitlab-tmp`. PostgreSQL backups use `gitlab-db-backups`. Active object storage is in `gitlab-garage`.

For `backup-utility`, use `--backend-data s3 --backend-backup s3 --s3tool-data s3cmd --s3tool-backup s3cmd --s3config /backup-object-storage/config`. The toolbox init container generates this config using the `gitlab-backups` secret.
