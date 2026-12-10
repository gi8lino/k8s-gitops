# Network policies

Global default-deny and Flux controller policies live in `cluster/flux/networkpolicies/`. Keep workload policies next to the workload, including policies that authorize traffic in other namespaces.

Use `toServices` for named Service dependencies, `toEndpoints` for direct pod access (operators, DNS, metrics and replication), `fromEndpoints` for ingress, and `toFQDNs` for external DNS destinations. Explicitly specify Service namespaces and backend `targetPort` values, not frontend Service ports.

```yaml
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

## Troubleshoot

```sh
task network -- --strict
kubectl -n media get svc sabnzbd -o yaml
kubectl -n media get endpointslices -l kubernetes.io/service-name=sabnzbd -o yaml
kubectl -n media get pods -l app.kubernetes.io/name=sabnzbd --show-labels
hubble observe --namespace media --verdict DROPPED
```

The checker inspects live selectors and Service backends; it does not simulate Cilium policy evaluation or test connectivity. Zero matches may be normal for scaled-down workloads and completed Jobs.

[Cilium policy documentation](https://docs.cilium.io/en/stable/security/policy/)
