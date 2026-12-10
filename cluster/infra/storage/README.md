# Storage

## Retained backup volume

The old MinIO backup PVC has a `Retain` reclaim policy. Its data is on `nfs.srv.${BASE_DOMAIN}` at `/volume1/backup/kubernetes/minio-minio-pvc-bf432d71-843d-4a50-863a-7569e9fc2d9e`. Do not delete this directory until the backups are no longer needed.
