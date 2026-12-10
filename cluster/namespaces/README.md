# Namespaces

All workload namespaces are provisioned by the `namespaces` Flux Kustomization. The `apps`, `infra` and `platform` directories mirror workload responsibility; these are not separate reconciliation owners. `syncflaer` is retained in `infra` as a legacy namespace until its use is reviewed.

Keep namespace names and labels unchanged when moving stacks. In particular, `k8up: backup-enabled` controls backup-related policies. Namespace pruning is disabled both on the Flux owner and on each Namespace. Removal from Git is not deletion; namespace deletion is a separate, deliberate administrative action. The built-in Kubernetes namespaces and the Flux bootstrap namespace are not managed here.
