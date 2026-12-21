# Bootstrap

Resources that must survive `terraform destroy` of the main config:

- `toystorey-github-actions`: managed identity that GitHub Actions logs in as (OIDC, no secrets)
- Federated credential: only workflows on `main` in our repo can use it
- Reader on `rg-toystorey-tfstate`, so the login works even when the app is destroyed

The identity is created in the same region as `rg-toystorey-tfstate`, so the region is only set in one place
(when the resource group is created in step 1 of `../README.md`).

The main config gives the identity Contributor on `rg-toystorey`. That role is removed by
`terraform destroy` and comes back with `terraform apply`. While the app is destroyed, the deploy workflow
logs in, sees that nothing is deployed and skips.

## Run once · 🆕 First time only
Requires the state storage and the **Storage Blob Data Contributor** role from step 1 in `../README.md`.
```bash
cd infra/bootstrap
terraform init -backend-config=../backend.hcl -backend-config="key=bootstrap.tfstate"
terraform apply
terraform output
```
Add the three outputs as repository secrets in GitHub (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`).
They are ids, not passwords, but keeping them as secrets keeps them out of logs.

Then continue with step 4 in `../README.md`. When the main config is applied, the identity gets its role on the app resource group.
