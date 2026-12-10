#!/usr/bin/env python3
"""Validate Flux dependsOn relations and generate dependency documentation.

This script scans YAML manifests for Flux `Kustomization` and `HelmRelease`
resources, checks that all `spec.dependsOn` targets exist, detects dependency
cycles per resource kind, and generates Mermaid diagrams and Markdown documentation.
"""

import argparse
import os
import sys
from collections import defaultdict

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required. Run task hack:python-env, then use .venv/bin/python.")

RESOURCE_KINDS = ("Kustomization", "HelmRelease")


def node_key(kind: str, namespace: str, name: str) -> str:
    """Build a stable node identifier for a Flux resource."""
    return f"{kind}/{namespace}/{name}"


def load_documents(path: str):
    """Load all YAML documents from a file and keep only mapping documents."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            docs = list(yaml.safe_load_all(f))
        return [d for d in docs if isinstance(d, dict)]
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(f"Failed to parse {path}: {exc}") from exc


def find_cycle(nodes, edges):
    """Return one dependency cycle path if present, otherwise None."""
    graph = defaultdict(list)
    for src, dst in edges:
        graph[src].append(dst)

    visiting = set()
    visited = set()
    path = []

    def dfs(node):
        visiting.add(node)
        path.append(node)
        for neighbor in graph[node]:
            if neighbor in visiting:
                idx = path.index(neighbor) if neighbor in path else 0
                return path[idx:] + [neighbor]
            if neighbor in visited:
                continue
            cycle = dfs(neighbor)
            if cycle:
                return cycle
        path.pop()
        visiting.remove(node)
        visited.add(node)
        return None

    for n in nodes:
        if n in visited:
            continue
        cycle = dfs(n)
        if cycle:
            return cycle
    return None


def edge_lines(kind, resources, edges):
    """Render human-readable edge lines for markdown documentation."""
    out = [f"### {kind} edges", ""]
    if not edges:
        out.append("- none")
        out.append("")
        return out
    for src, dst in sorted(edges):
        if src not in resources or dst not in resources:
            continue
        s = resources[src]
        d = resources[dst]
        out.append(f"- `{s['namespace']}/{s['name']}` -> `{d['namespace']}/{d['name']}`")
    out.append("")
    return out


def transitive_reduction(nodes, edges):
    """Keep only dependency edges not implied by another dependency path."""
    graph = {node: set() for node in nodes}
    for src, dst in edges:
        if src in graph and dst in graph:
            graph[src].add(dst)

    def reachable(start, target):
        pending = [start]
        visited = set()
        while pending:
            node = pending.pop()
            if node == target:
                return True
            if node not in visited:
                visited.add(node)
                pending.extend(graph[node] - visited)
        return False

    return sorted((src, dst) for src, deps in graph.items() for dst in deps
                  if not any(reachable(other, dst) for other in deps - {dst}))


def resource_layer(resource):
    """Classify Kustomizations by their logical repository layer."""
    for prefix in ("infra", "platform", "app", "external"):
        if resource["name"].startswith(prefix + "-"):
            return prefix
    return "foundation"


def build_mermaid(resources, edges, kind, overview=False):
    """Render prerequisite-first Mermaid diagrams with stable node identifiers."""
    nodes = {key: res for key, res in resources.items() if res["kind"] == kind}
    edges = sorted(set((src, dst) for src, dst in edges if src in nodes and dst in nodes))
    if overview:
        edges = transitive_reduction(nodes, edges)
    deps = defaultdict(set)
    used = set()
    for src, dst in edges:
        deps[src].add(dst)
        used.add(dst)

    groups = defaultdict(list)
    for key, res in sorted(nodes.items()):
        layer = resource_layer(res) if kind == "Kustomization" else "helm"
        # Merge only terminal nodes with identical prerequisites in the same layer.
        group = (layer, tuple(sorted(deps[key])), key if not overview or key in used else "")
        groups[group].append(key)

    lines = ["flowchart TD"]
    aliases = {}
    colors = {
        "foundation": ("#e2e8f0", "#64748b"),
        "infra": ("#dbeafe", "#2563eb"),
        "platform": ("#dcfce7", "#15803d"),
        "app": ("#f3e8ff", "#7e22ce"),
        "external": ("#ffedd5", "#c2410c"),
        "helm": ("#e0f2fe", "#0369a1"),
    }
    for index, (group, members) in enumerate(sorted(groups.items())):
        layer, prerequisites, _ = group
        identifier = f"n{index}"
        labels = [nodes[key]["name"] if overview and nodes[key]["namespace"] == "flux-system"
                  else f"{nodes[key]['namespace']}/{nodes[key]['name']}" for key in members]
        if overview and not prerequisites and not any(key in used for key in members):
            labels.insert(0, "Independent (no dependsOn)")
        label = "<br/>".join(labels)
        lines.append(f'    {identifier}["{label}"]:::{layer}')
        aliases.update((key, identifier) for key in members)
    for src, dst in sorted({(aliases[src], aliases[dst]) for src, dst in edges}):
        lines.append(f"    {dst} --> {src}")
    for layer in sorted({group[0] for group in groups}):
        fill, stroke = colors[layer]
        lines.append(f"    classDef {layer} fill:{fill},stroke:{stroke},color:#172033")
    return "\n".join(lines)


OVERVIEW_START = "<!-- flux-dependency-graph:start -->"
OVERVIEW_END = "<!-- flux-dependency-graph:end -->"


def mermaid_block(graph):
    """Wrap Mermaid source for GitHub Markdown rendering."""
    return f"```mermaid\n{graph}\n```"


def write_overview(path, graph):
    """Replace only the generated diagram between README markers."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if text.count(OVERVIEW_START) != 1 or text.count(OVERVIEW_END) != 1:
        raise ValueError(f"Expected exactly one pair of graph markers in {path}")
    before, rest = text.split(OVERVIEW_START, 1)
    if OVERVIEW_END not in rest:
        raise ValueError(f"Graph markers are out of order in {path}")
    _, after = rest.split(OVERVIEW_END, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{before}{OVERVIEW_START}\n\n{mermaid_block(graph)}\n\n{OVERVIEW_END}{after}")


def write_readme(path, resources, edges_by_kind):
    """Write the complete dependency reference with native Mermaid diagrams."""
    content = [
        "# Flux Dependency Graph", "",
        "Generated by `hack/check_flux_dependencies.py`.", "",
        "Regenerate from the repository root:", "", "```bash",
        "task hack:check-flux-deps", "```", "",
        f"- Total Flux resources: **{len(resources)}**",
        f"- Kustomizations: **{sum(r['kind'] == 'Kustomization' for r in resources.values())}**",
        f"- HelmReleases: **{sum(r['kind'] == 'HelmRelease' for r in resources.values())}**",
        f"- Kustomization dependsOn edges: **{len(edges_by_kind['Kustomization'])}**",
        f"- HelmRelease dependsOn edges: **{len(edges_by_kind['HelmRelease'])}**", "",
        "Arrows point from prerequisites to dependents. Only `spec.dependsOn` is",
        "shown, not ownership, health checks or runtime traffic. The root README",
        "contains a reduced Kustomization overview.", "",
    ]
    for kind in RESOURCE_KINDS:
        content.extend([f"## {kind} dependencies", "",
                        mermaid_block(build_mermaid(resources, edges_by_kind[kind], kind)), ""])
        content.extend(edge_lines(kind, resources, edges_by_kind[kind]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(content))


def main():
    """CLI entrypoint for validation and dependency artifact generation."""
    parser = argparse.ArgumentParser(description="Check Flux dependsOn graph")
    parser.add_argument("--root", default="cluster", help="Root directory to scan (default: cluster)")
    parser.add_argument("--check", dest="check", action="store_true", default=True, help="Enable validation checks")
    parser.add_argument("--no-check", dest="check", action="store_false", help="Disable validation checks")
    parser.add_argument("--write-readme", help="Write dependency markdown summary to PATH")
    parser.add_argument("--write-overview", help="Update the generated Mermaid diagram in PATH")
    args = parser.parse_args()

    resources = {}
    edges_by_kind = {"Kustomization": [], "HelmRelease": []}
    errors = []

    for dirpath, dirnames, filenames in os.walk(args.root):
        dirnames.sort()
        for filename in sorted(filenames):
            if not (filename.endswith(".yaml") or filename.endswith(".yml")):
                continue
            path = os.path.join(dirpath, filename)
            try:
                documents = load_documents(path)
            except ValueError as exc:
                errors.append(str(exc))
                continue
            for doc in documents:
                api_version = str(doc.get("apiVersion", ""))
                kind = str(doc.get("kind", ""))
                if "toolkit.fluxcd.io" not in api_version or kind not in RESOURCE_KINDS:
                    continue

                meta = doc.get("metadata", {})
                name = str(meta.get("name", ""))
                namespace = str(meta.get("namespace", "default"))
                key = node_key(kind, namespace, name)

                if key in resources:
                    errors.append(f"Duplicate resource: {key} ({resources[key]['path']}, {path})")
                    continue

                resources[key] = {
                    "kind": kind,
                    "name": name,
                    "namespace": namespace,
                    "path": path,
                }

                depends_on = doc.get("spec", {}).get("dependsOn")
                if not isinstance(depends_on, list):
                    continue
                for dep in depends_on:
                    dep_name = str(dep.get("name", ""))
                    dep_ns = str(dep.get("namespace", namespace))
                    target = node_key(kind, dep_ns, dep_name)
                    edges_by_kind[kind].append((key, target))

    for kind in RESOURCE_KINDS:
        for src, dst in edges_by_kind[kind]:
            if dst not in resources:
                errors.append(f"Missing dependency target: {src} -> {dst}")

    for kind in RESOURCE_KINDS:
        kind_nodes = [k for k, v in resources.items() if v["kind"] == kind]
        cycle = find_cycle(kind_nodes, edges_by_kind[kind])
        if cycle:
            errors.append(f"Cycle detected in {kind}: {' -> '.join(cycle)}")

    if args.check and errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1

    if errors and (args.write_overview or args.write_readme):
        print("ERROR: cannot generate diagrams for an invalid graph", file=sys.stderr)
        return 1

    try:
        if args.write_overview:
            write_overview(args.write_overview, build_mermaid(
                resources, edges_by_kind["Kustomization"], "Kustomization", overview=True))
        if args.write_readme:
            write_readme(args.write_readme, resources, edges_by_kind)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"Checked {len(resources)} Flux resources")
    print(f"Kustomization edges: {len(edges_by_kind['Kustomization'])}")
    print(f"HelmRelease edges: {len(edges_by_kind['HelmRelease'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
