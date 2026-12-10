# hack Directory

This directory contains useful scripts.

## Contents

- **check-policy-selectors.py** validates live network policy selectors and Service dependencies
- **cleanup_k8up_jobs.sh** cleans up stuck k8up jobs
- **generate_renovate_app_scopes.sh** generates Renovate app-scoped package rules for Docker updates
- **`task hack:k`** generates `kustomization.yaml` files with `kustomizer`
- **generate_secret_templates.sh** generates `secret.template` files for SOPS-encrypted Kubernetes secrets
- **list_helmrelease_namespaces.sh** prints namespaces used by HelmRelease manifests
- **update_slack_helmrelease_alert.sh** updates HelmRelease alert eventSources with discovered namespaces

## Flux dependency graph

```console
task hack:check-flux-deps
```

Requires Python 3. Task automatically creates `.venv` and installs the pinned
PyYAML dependency when needed. GitHub renders the generated Mermaid diagrams
in the root README and `cluster/flux/DEPENDENCIES.md`; no Graphviz or SVG files
are needed. The checker validates declared `dependsOn` targets and cycles.

For validation without regenerating documentation, run:

```console
task hack:python-env
.venv/bin/python hack/check_flux_dependencies.py --check
```

## check-policy-selectors

```console
task hack:check-selectors
task hack:check-selectors -- --strict
```

Checks live Cilium and Kubernetes network policies against pods, Services and
EndpointSlices in the current kubectl context. Requires Python 3, kubectl and
cluster-wide list access to these resources and namespaces. No cluster resources
are modified.

Exit codes: `0` no errors, `1` validation errors (or warnings with `--strict`),
`2` kubectl or argument errors. See [network policy conventions](../.github/docs/networkpolicies.md)
for diagnostic meanings and limitations.

Run tests without cluster access:

```console
python3 -m unittest discover -s hack/tests -p test_check_policy_selectors.py
```

## cleanup_k8up_jobs

```console
Usage: cleanup_k8up_jobs.sh [-A|--all-namespaces] [-h|--help]

Delete Jobs owning terminating pods labeled 'k8upjob=true', then remove
those pods' finalizers. Defaults to the current kubectl namespace.

-A, --all-namespaces   search in all namespaces
-h, --help             display this help and exit
```

## generate kustomizations

```console
task hack:k
```

Runs `kustomizer` across the `cluster` tree while excluding generated and
configuration-only directories.

## generate_secret_templates

```console
Usage: generate_secret_templates.sh [-f|--force]
                                    | [-h|--help]

Generates 'secret.template' files for SOPS-encrypted Kubernetes secrets.
Unencrypted secret will be automatically decrypted!

-f, --force         override existing templates
-h, --help          display this help and exit
```

## generate_renovate_app_scopes

```console
Usage: generate_renovate_app_scopes.sh [OUTPUT_FILE]

Builds .github/renovate/appScopes.json5 with per-app Docker scope rules.
Scopes come from workload labels and HelmRelease metadata under `cluster/apps`,
`cluster/infra`, and `cluster/platform`.
```

## list_helmrelease_namespaces

```console
Usage: list_helmrelease_namespaces.sh [PATH ...]

Prints the unique namespaces used by HelmRelease manifests under the given
paths (defaults to ./cluster).
```

## update_slack_helmrelease_alert

```console
Usage: update_slack_helmrelease_alert.sh --alert-file ALERT_FILE [PATH ...]

Finds HelmRelease manifests under the given paths (defaults to ./cluster),
collects their namespaces, and updates the HelmRelease Alert eventSources
in the provided ALERT_FILE.
```

## schema

Iterates over each ".yaml" file and tries to add the yaml-schema to the file.
