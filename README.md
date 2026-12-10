# k8s-gitops

![Kubernetes](https://i.imgur.com/p1RzXjQ.png)

## :loudspeaker:&nbsp; About

This repository contains my entire Kubernetes cluster setup built on K3s and managed by Flux v2.\
Secrets are encrypted and managed with [SOPS](https://github.com/mozilla/sops).

See these manuals for an initial deployment:

- [Install pre-commit Hooks](./.github/docs/precommit.md)
- [Setting up GnuPG keys](./.github/docs/gpg.md)
- [Initial flux deployment](./.github/docs/flux.md)

## 🧰 Prerequisites

- `flux` command-line tools for bootstrap and reconciliation.
- `kubectl` configured against the target K3s cluster.
- `age`/GnuPG plus the SOPS configuration used for secrets.

---

## GitOps

[Flux](https://github.com/fluxcd/flux2) watches my cluster folder (see `Repository Structure` below) and makes the changes to my cluster based on the YAML manifests.

[Renovate](https://github.com/renovatebot/renovate) is a very useful tool that when configured will start to create PRs in your GitHub repository when Docker images, Helm charts or anything else that can be tracked has a newer version. The configuration for Renovate is located [here](./.github/renovate.json5)

There are also a couple GitHub workflows included in this repository that will help automate some processes. See [here](.github/workflows/README.md) for more information.

## :open_file_folder:&nbsp; Repository Structure

The repository is organized by responsibility, not a mandatory linear deployment order:

- **cluster/flux** — Flux bootstrap, sources, shared variables and reconciliation configuration
- **cluster/namespaces** — centrally provisioned workload namespaces, protected against pruning
- **cluster/crds** — central CRD aggregation; definitions live beside their controllers
- **cluster/infra** — Kubernetes networking, storage and controllers
- **cluster/platform** — shared identity, backup, storage and operations services
- **cluster/apps** — user-facing application stacks
- **cluster/external** — integrations with services outside Kubernetes
- **cluster/networkpolicies** — cluster-wide Cilium network policies

See the [Flux dependency graph](cluster/flux/DEPENDENCIES.md) and [migration and ownership guide](.github/docs/flux-layout.md).

These directories are not tracked by Flux but are useful nonetheless:

- **.github** directory contains GitHub related files
- **.taskfiles** directory contains [go-task](https://github.com/go-task/task) related files
- **hack** directory contains useful scripts

---

## Flux dependencies

The graph shows the declared Kustomization reconciliation prerequisites. Arrows
point from prerequisites to dependent stacks. Transitive edges are omitted for
readability, and independent leaf stacks with the same prerequisites may share
one box. The diagram does not represent runtime service dependencies or resource
ownership.

<!-- flux-dependency-graph:start -->

```mermaid
flowchart TD
    n0["app-gitlab<br/>app-nextcloud"]:::app
    n1["app-debug"]:::app
    n2["app-healthchecks<br/>app-media"]:::app
    n3["app-echo<br/>app-filebrowser<br/>app-kumbuka<br/>app-motus"]:::app
    n4["external-tools-server<br/>external-vpn-server"]:::external
    n5["external-snapraid"]:::external
    n6["Independent (no dependsOn)<br/>cloudnative-pg-crds<br/>cnpg-plugin-barman-cloud-crds<br/>flux-controllers<br/>kube-prometheus-stack-crds"]:::foundation
    n7["cluster"]:::foundation
    n8["crds"]:::foundation
    n9["namespaces"]:::foundation
    n10["networkpolicies"]:::foundation
    n11["flux-runtime"]:::foundation
    n12["infra-cilium"]:::infra
    n13["infra-certificates"]:::infra
    n14["infra-envoy-gateway"]:::infra
    n15["infra-gateways"]:::infra
    n16["infra-coredns"]:::infra
    n17["infra-cloudflare-config"]:::infra
    n18["infra-barman-cloud"]:::infra
    n19["infra-intel-gpu-plugin<br/>infra-metrics-server<br/>infra-reloader"]:::infra
    n20["infra-cert-manager"]:::infra
    n21["infra-cloudflare-operator"]:::infra
    n22["infra-cnpg"]:::infra
    n23["infra-storage"]:::infra
    n24["platform-keycloak"]:::platform
    n25["platform-observability"]:::platform
    n26["platform-renovate"]:::platform
    n27["platform-garage"]:::platform
    n28["platform-k8up"]:::platform
    n15 --> n0
    n18 --> n0
    n27 --> n0
    n15 --> n1
    n14 --> n10
    n15 --> n11
    n8 --> n12
    n9 --> n12
    n20 --> n13
    n20 --> n14
    n13 --> n15
    n14 --> n15
    n12 --> n16
    n21 --> n17
    n22 --> n18
    n16 --> n19
    n15 --> n2
    n23 --> n2
    n16 --> n20
    n16 --> n21
    n16 --> n22
    n16 --> n23
    n15 --> n24
    n18 --> n24
    n27 --> n24
    n15 --> n25
    n23 --> n25
    n23 --> n26
    n23 --> n27
    n27 --> n28
    n24 --> n3
    n12 --> n4
    n15 --> n5
    n7 --> n8
    n7 --> n9
    classDef app fill:#f3e8ff,stroke:#7e22ce,color:#172033
    classDef external fill:#ffedd5,stroke:#c2410c,color:#172033
    classDef foundation fill:#e2e8f0,stroke:#64748b,color:#172033
    classDef infra fill:#dbeafe,stroke:#2563eb,color:#172033
    classDef platform fill:#dcfce7,stroke:#15803d,color:#172033
```

<!-- flux-dependency-graph:end -->

See the [complete dependency graph](cluster/flux/DEPENDENCIES.md) for all explicit
Kustomization and HelmRelease dependencies.

Regenerate the Mermaid diagrams and dependency documentation (Python dependencies are installed into `.venv` by Task):

```bash
task hack:check-flux-deps
```

---

## Network policies

Cilium controls pod ingress and egress. See the [network policy conventions](.github/docs/networkpolicies.md) for choosing selectors, Service references, and validating policies against the live cluster.

---

## 🔐 Identity and Access

Keycloak provides one SSO realm, while application authorization is divided
into two independent access profiles:

- `primary` protects personal, operational, and infrastructure applications
  intended for the main homelab operators.
- `family` contains applications that are safe to share with household
  members.

Users can belong to either profile or to both; `family` is not a child or a
less-privileged version of `primary`. Each profile has its own realm role,
restricted authentication flow, and shared Envoy OIDC client (`envoy-primary`
or `envoy-family`). Applications are assigned to a profile, and Keycloak checks
the corresponding role during login. This makes onboarding a user or sharing a
new application a group-level change instead of a collection of per-user
permissions.

Administrative privileges use a separate `admins` group. Being allowed to use
an application therefore never grants permission to administer that application
or the Keycloak realm.

---

## 🌐 DNS

### Gateways

Ports `80/443` forward to the two Envoy Gateway data planes: `gateway-internal` serves my home network plus services that need both internal and tightly scoped external access, whereas `gateway-external` is reserved for fully public workloads. Cloudflare fronts the external Gateway, and dedicated Cilium network policies only permit traffic originating from Cloudflare's published ranges; everything else is dropped before it reaches Envoy. The external Gateway also blocks admin portals and direct login endpoints so only sanctioned entry points reach the services, and my router port-forwards the public ports to `gateway-external` while internal-only traffic stays within `gateway-internal`.

- `gateway-internal`: LAN access, internal workloads, and hybrid services exposed through Pi-hole's dnsmasq.
- `gateway-external`: Cloudflare-facing public endpoints, owner-managed blocks on sensitive admin traffic, and router port-forwards for the internet.

```mermaid
flowchart LR
    Cloudflare --> Router
    Router[Home Router]
    Router --> GatewayExternal(gateway-external) --> ExternalServices
    Lan --> Router
    Router --> Pihole --> GatewayInternal --> InternalServices
    GatewayInternal --> ExternalServices
    linkStyle 0 stroke:#1f77b4,stroke-width:2px
    linkStyle 1 stroke:#1f77b4,stroke-width:2px
    linkStyle 2 stroke:#1f77b4,stroke-width:2px
    linkStyle 3 stroke:#2ca02c,stroke-width:2px
    linkStyle 4 stroke:#2ca02c,stroke-width:2px
    linkStyle 5 stroke:#2ca02c,stroke-width:2px
    linkStyle 6 stroke:#2ca02c,stroke-width:2px
    linkStyle 7 stroke:#2ca02c,stroke-width:2px
```

### Internal DNS

Internal DNS relies on the built-in [dnsmasq](https://thekelleys.org.uk/dnsmasq/doc.html) of [pihole](https://pi-hole.net) deployed on a raspberry pi, which forwards every lookup to `gateway-internal` so internal applications are reachable only via the internal gateway. Pi-hole also handles ad blocking.

### External DNS

[cloudflare-operator](https://github.com/containeroo/cloudflare-operator) is deployed in my cluster and ingresses with the annotation `cloudflare-operator.io/type=CNAME` and `cloudflare-operator.io/content=${BASE_DOMAIN}` will be synced with [Cloudflare](https://www.cloudflare.com/).

### Dynamic DNS

[cloudflare-operator](https://github.com/containeroo/cloudflare-operator) syncs also my external IPv4 address with [Cloudflare](https://www.cloudflare.com/).

---

## :hugs:&nbsp; Thanks

Huge thanks to the community at [k8s@home](https://github.com/k8s-at-home) for the awesome templates and the Kubernetes at home logo!
