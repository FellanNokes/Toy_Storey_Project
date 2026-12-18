# Bootstrap

Resources that must survive `terraform destroy` of the main config:

- `toystorey-github-actions`: managed identity that GitHub Actions logs in as (OIDC, no secrets)
- Federated credential: only workflows on `main` in our repo can use it
- Reader on `rg-toystorey-tfstate`, so the login works even when the app is destroyed

The main config gives the identity Contributor on `rg-toystorey`. That role is removed by
`terraform destroy` and comes back with `terraform apply`. While the app is destroyed, the deploy workflow
logs in, sees that nothing is deployed and skips.

## Run once
Requires the state storage from step 1 in `../README.md`.
```bash
cd infra/bootstrap
terraform init -backend-config=../backend.hcl -backend-config="key=bootstrap.tfstate"
terraform apply
terraform output
```
Add the three outputs as repository secrets in GitHub (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`).
They are ids, not passwords, but keeping them as secrets keeps them out of logs.

Then apply the main config (`cd .. && terraform apply`) so the identity gets its role on the app resource group.
