# k8s-gitops

![Kubernetes](https://i.imgur.com/p1RzXjQ.png)

My K3s homelab, managed by Flux, secured with Cilium and SOPS, and updated by Renovate.

## Documentation

[Documentation site](https://gi8lino.github.io/k8s-gitops/) · [Browse Markdown](docs/index.md) · [Dependency reference](docs/dependencies/index.md)

## Repository layout

| Directory | Responsibility |
| --- | --- |
| `cluster/flux` | Flux bootstrap, sources, configuration and shared variables |
| `cluster/flux/bootstrap/namespaces` | Namespace provisioning |
| `cluster/flux/bootstrap/crds` | Central CRD aggregation |
| `cluster/infra` | Networking, storage and Kubernetes controllers |
| `cluster/platform` | Shared identity, backups, storage and observability |
| `cluster/apps` | Application stacks |
| `cluster/external` | External integrations |
| `cluster/flux/networkpolicies` | Cluster-wide and Flux controller Cilium policies |
| `docs` | Kumbuka documentation |
| `hack` | Maintenance and validation scripts |

## Dependencies

This overview groups explicit dependencies by responsibility; arrows do not mean an entire layer must be Ready before another can start. See the [individual dependency graphs](docs/dependencies/index.md) for actual Kustomization and HelmRelease relationships.

<!-- flux-dependency-graph:start -->

```mermaid
flowchart TD
    app["Applications"]
    cluster["Flux cluster"]
    crds["CRDs"]
    external["External integrations"]
    flux_runtime["Flux runtime"]
    independent["Independent Flux / upstream CRD owners"]
    infra["Infrastructure"]
    namespaces["Namespaces"]
    networkpolicies["Cluster network policies"]
    platform["Platform"]
    infra --> app
    platform --> app
    cluster --> crds
    infra --> external
    infra --> flux_runtime
    crds --> infra
    namespaces --> infra
    cluster --> namespaces
    infra --> networkpolicies
    infra --> platform
```

<!-- flux-dependency-graph:end -->

## Development

Run `task --list` for maintenance tasks, `task hack:check-flux-deps` to validate and regenerate dependency documentation, and `task docs:serve` to preview the site.

## Thanks

Thanks to the [k8s@home](https://github.com/k8s-at-home) community for its templates and logo.
