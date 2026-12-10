# k8s-gitops

![Kubernetes](https://i.imgur.com/p1RzXjQ.png)

My K3s homelab managed by Flux, with Cilium, SOPS and Renovate.

[Documentation](https://gi8lino.github.io/k8s-gitops/) · [Source](docs/content/index.md) · [Dependencies](docs/content/dependencies/index.md)

## Layout

- `cluster/flux`: bootstrap, namespaces, CRD aggregation, sources, policies and notifications.
- `cluster/infra`: networking, storage and controllers.
- `cluster/platform`: shared services.
- `cluster/apps`: application stacks.
- `cluster/external`: external integrations.
- `hack`: maintenance scripts and tests.

## Dependencies

Arrows show grouped dependencies, not whole-layer readiness gates.

<!-- flux-dependency-graph:start -->

```mermaid
flowchart TD
    app["Applications"]
    cluster["Flux cluster"]
    crds["CRDs"]
    external["External integrations"]
    flux_runtime["Flux runtime"]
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

```sh
task --list
task deps
task test
task docs:serve
```

Thanks to the [k8s@home](https://github.com/k8s-at-home) community for its templates and logo.
