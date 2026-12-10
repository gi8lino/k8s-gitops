# Network policy conventions

Cilium policies are stored with their applications or infrastructure under `cluster/apps`, `cluster/infra`, `cluster/platform` and `cluster/external`. Cluster-wide policies live under `cluster/flux/networkpolicies`. The `networkpolicies` owner reconciles only `deny-all-egress.yaml`; the root `cluster` owner explicitly includes the four Flux controller policies in the same directory. Keep permission changes declarative and review both sides of each connection when ingress and egress are restricted.

## Choose the destination by responsibility

| Construct | Use for |
| --- | --- |
| `endpointSelector` | Workloads subject to a policy |
| `fromEndpoints` | Authorized source workload identities |
| `toServices` | Named Kubernetes Service dependencies |
| `toEndpoints` | Workload identities, direct instance access and pod discovery |
| `toEntities` | Infrastructure entities such as `kube-apiserver` |
| `toFQDNs` | External DNS-based destinations |
| `toCIDR` / `toCIDRSet` | Explicit IP prefixes |

Prefer `k8sService` with an explicit `serviceName` and `namespace` when the application or Gateway route depends on a named Service. Use `k8sServiceSelector` only when deliberately selecting multiple Services by their **metadata labels**. Omitting the namespace can match Services in any namespace.

For a selector-based Service, Cilium derives an endpoint selector from the Service's `spec.selector`. The policy follows selector changes and permits matching pod identities even when a client uses a Pod IP directly. It does not force traffic through a ClusterIP, add a network hop, or enforce Service port mappings. A Service selector change can change the authorized workload set; review that change as a security-sensitive change.

Keep `toPorts` explicit and use the backend port (`targetPort`), not the Service frontend `port` when they differ. Named policy ports refer to destination container port names, not arbitrary Service port names.

Example: permit Radarr to reach SABnzbd on its application port.

```yaml
---
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: radarr-egress-sabnzbd
  namespace: media
spec:
  endpointSelector:
    matchLabels:
      app.kubernetes.io/name: radarr
  egress:
    - toServices:
        - k8sService:
            serviceName: sabnzbd
            namespace: media
      toPorts:
        - ports:
            - port: "8080"
              protocol: TCP
```

Keep ingress authorization on `fromEndpoints`; there is no corresponding `fromServices` selector. For direct instance communication, DNS infrastructure, operator traffic, replication and PodMonitor discovery, prefer `toEndpoints`. For database clients that use the CloudNativePG `-rw` Service, use that named Service to follow primary selection, rather than granting access to all instances. Preserve separate health-check and metrics port restrictions.

Selectorless Services are different: Cilium derives CIDR selectors from their backend IPs. This does not give them the same pod-identity semantics as ordinary Services. ExternalName Services should not be assumed to authorize DNS names; prefer an appropriate `toFQDNs` rule for external DNS dependencies.

## Validate live policies

After Flux reconciles, run from the repository root:

```bash
task hack:check-selectors
```

For stricter review, make warnings fail the command too:

```bash
task hack:check-selectors -- --strict
```

The checker reads the current kubectl context without modifying resources. It checks Cilium `spec` and `specs`, workload and peer selectors, Kubernetes NetworkPolicy peers, named Service references, Service metadata selectors, Service pod selectors, and IP EndpointSlice backends for selectorless Services. It checks destination ports against resolved Service backend ports, including numeric and named target ports, protocols and policy port ranges.

- **Error:** missing referenced Service, selector matching zero pods, or selectorless Service without IP backends.
- **Warning:** omitted Service namespace, unrestricted ports, ExternalName dependency, or policy port that matches no resolved Service backend port.
- Exit code `0` means no errors; `1` means errors or strict-mode warnings; `2` means a command or argument failure.

A warning about a port is not proof of a broken policy: direct Pod IP access may intentionally target a port not exposed by the Service. Numeric Service target ports do not require a declared container port. The checker only checks whether a policy port/range overlaps a resolved backend port, not whether every port in a range or protocol is necessary. A matching Service selector does not prove that pods are ready, Cilium-managed, or listening. Zero matches can also be temporary for scaled-down apps, completed Jobs or during reconciliation. The script is a snapshot-based diagnostic, not a Cilium policy simulator; it does not evaluate policy unions, deny precedence, DNS, actual connectivity, node selectors or readiness. It needs list permissions for namespaces, pods, Services, EndpointSlices and all three supported policy kinds.

Inspect warnings against the live Service and its backends:

```bash
kubectl -n media get svc sabnzbd -o yaml
kubectl -n media get endpointslices -l kubernetes.io/service-name=sabnzbd -o yaml
kubectl -n media get pods -l app.kubernetes.io/name=sabnzbd --show-labels
hubble observe --namespace media --verdict DROPPED
```

For a new Helm chart or operator-generated Service, verify its actual name, selector and target ports before changing a policy. Keep the previous rule if the Service does not describe the intended workload boundary.

## References

- [Cilium Layer 3 policies](https://docs.cilium.io/en/stable/security/policy/layer3/)
- [Cilium Layer 4 policies](https://docs.cilium.io/en/stable/security/policy/layer4/)
- [Cilium Kubernetes constructs](https://docs.cilium.io/en/stable/security/policy/kubernetes/)
