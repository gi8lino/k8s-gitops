# platform Directory

Shared services for applications and cluster operations.

- backup/k8up — backup operator and cluster resource backups
- garage — shared S3 backup storage, bootstrap and management UI
- keycloak — identity, PostgreSQL, Warden and Warden WebUI
- observability — Prometheus, Grafana, Alertmanager and supporting components
- renovate — dependency updates and cache

Each stack is reconciled independently; applications depend only on the
services required for reconciliation or startup.
