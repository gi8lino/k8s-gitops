# GitHub webhook

```sh
kubectl -n flux-system get receiver flux-system -o jsonpath='{.status.webhookPath}{"\n"}'
```

In the repository's webhook settings, use `https://flux-webhook.${BASE_DOMAIN}` followed by the returned path. Set the secret to the token stored in `github-webhook-token`, select `application/json` and push events.

The receiver refreshes the `cluster` GitRepository. Flux reconciles the Kustomizations that reference it when the revision changes.
