# Infrastructure (Azure, Terraform)

Backend and dashboard run as two Azure Container Apps in one standard (workload profiles) environment.

```
Internet ──> dashboard (external ingress, :8501) ──> backend (internal ingress, :8000) ──> Snowflake (marts)
                    │                                      │
                    └──────── images pulled from ACR with a managed identity ────────┘
```

| File | What |
|---|---|
| `providers.tf`, `backend.tf` | Providers and remote state |
| `variables.tf` | All settings, Snowflake values are passed in |
| `resource-group.tf`, `random.tf` | Resource group and a unique suffix |
| `log-analytics.tf` | Logs from the containers |
| `acr.tf`, `identity.tf` | Container registry and the identity that pulls from it |
| `container-app-environment.tf` | The Container Apps environment (standard, not express) |
| `backend-app.tf`, `dashboard-app.tf` | The two container apps |
| `github-identity.tf` | Gives the GitHub Actions identity (from `bootstrap/`) access to the app |
| `outputs.tf` | Names and URLs |
| `bootstrap/` | Long-lived resources that survive `terraform destroy`, see `bootstrap/README.md` |

| Label | Meaning |
|---|---|
| 🆕 **First time only** | Done once. Skip it when you deploy again after a `terraform destroy` |
| 🔁 **Every deploy** | Needed every time the app is created, also after a `terraform destroy` |

> **Git Bash on Windows:** run `export MSYS_NO_PATHCONV=1` first. Otherwise Git Bash turns Azure ids
> like `/subscriptions/...` into Windows paths and `az` commands fail with `MissingSubscription`.

## Deploy

### 0. Requirements · 🆕 First time only
- Azure CLI and Terraform installed, `az login`, `az account set --subscription <id>`
- Up to date Azure CLI with the Container Apps extension (step 5 needs `--environment-mode`):
  ```bash
  az upgrade
  az extension add --name containerapp --upgrade
  ```
  Restart the terminal after `az upgrade`, the install path can change.
- **Owner**, or **Contributor + User Access Administrator**, on the subscription (Terraform creates role assignments)
- Docker Desktop running (images are built locally, see step 6)
- Register the resource providers once per subscription:
  ```bash
  az provider register --namespace Microsoft.App
  az provider register --namespace Microsoft.OperationalInsights
  az provider register --namespace Microsoft.ContainerRegistry
  ```
  Check with `az provider show -n Microsoft.App --query registrationState -o tsv`, it should say `Registered`.

### 1. Remote state · 🆕 First time only
```bash
az group create -n rg-toystorey-tfstate -l austriaeast
az storage account create -n sttoystoreytfstate -g rg-toystorey-tfstate -l austriaeast --sku Standard_LRS --allow-blob-public-access false
az storage container create -n tfstate --account-name sttoystoreytfstate --auth-mode login
```
The storage account name must be globally unique, change it if it is taken (and in `backend.hcl`).

Everyone who runs Terraform needs **Storage Blob Data Contributor** on the storage account
(Owner on the subscription is not enough for the data in it):
```bash
az role assignment create \
  --role "Storage Blob Data Contributor" \
  --assignee "$(az ad signed-in-user show --query id -o tsv)" \
  --scope "$(az storage account show -n sttoystoreytfstate -g rg-toystorey-tfstate --query id -o tsv)"
```
It can take up to 10 minutes before the role works. A `403 AuthorizationPermissionMismatch` in `terraform init` means it has not yet.

### 2. Config files · 🆕 First time only (per person and clone)
```bash
cp backend.hcl.example backend.hcl
cp terraform.tfvars.example terraform.tfvars   # fill in the Snowflake values
```
Both are gitignored.

### 3. Bootstrap · 🆕 First time only
Creates the identity GitHub Actions uses for deploys. It must exist before the main config, see `bootstrap/README.md`.
```bash
cd bootstrap
terraform init -backend-config=../backend.hcl -backend-config="key=bootstrap.tfstate"
terraform apply
terraform output   # add these three as GitHub secrets
cd ..
```
GitHub: **Settings → Secrets and variables → Actions**: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.

### 4. Init · 🆕 First time only (per person and clone)
```bash
terraform init -backend-config=backend.hcl
terraform validate
```

### 5. Container Apps environment · 🔁 Every deploy
Terraform creates an **express** environment in our subscription, even with the Consumption workload profile,
and express drops the registry settings so the apps cannot pull from ACR. The mode can never change after creation.
So the environment is created with the Azure CLI and imported into Terraform:
```bash
export MSYS_NO_PATHCONV=1

# Log Analytics first, the environment sends its logs there
terraform apply -target=azurerm_log_analytics_workspace.logs
WS_ID=$(az monitor log-analytics workspace show -g rg-toystorey -n toystorey-logs --query customerId -o tsv)
WS_KEY=$(az monitor log-analytics workspace get-shared-keys -g rg-toystorey -n toystorey-logs --query primarySharedKey -o tsv)

# Takes 10–20 minutes, do not cancel it
az containerapp env create -n toystorey-cae -g rg-toystorey -l austriaeast \
  --logs-workspace-id "$WS_ID" --logs-workspace-key "$WS_KEY" \
  --environment-mode WorkloadProfiles
```

Check the mode, it must say `WorkloadProfiles`:
```bash
SUB=$(az account show --query id -o tsv)
az rest --method get \
  --url "https://management.azure.com/subscriptions/$SUB/resourceGroups/rg-toystorey/providers/Microsoft.App/managedEnvironments/toystorey-cae?api-version=2026-07-01" \
  --query properties.environmentMode -o tsv
```

Import it, `plan` must say **No changes**:
```bash
ENV_ID=$(az containerapp env show -n toystorey-cae -g rg-toystorey --query id -o tsv)
terraform import azurerm_container_app_environment.env "$ENV_ID"
terraform plan -target=azurerm_container_app_environment.env
```

### 6. Registry, then push the images · 🔁 Every deploy
The container apps can only be created when their images exist in ACR. `terraform destroy` deletes the registry with all images,
so this is needed every time. ACR Tasks (`az acr build`) is not available in `austriaeast`, so the images are built locally with Docker.
```bash
terraform apply -target=azurerm_role_assignment.acr_pull
ACR=$(az acr list -g rg-toystorey --query "[0].name" -o tsv)
az acr login -n "$ACR"

# from the repo root
cd ..
docker build -t "$ACR.azurecr.io/backend:latest" -f backend/Dockerfile .
docker push "$ACR.azurecr.io/backend:latest"
docker build -t "$ACR.azurecr.io/dashboard:latest" -f dashboard/Dockerfile .
docker push "$ACR.azurecr.io/dashboard:latest"
cd infra

az acr repository list -n "$ACR" -o table   # should list backend and dashboard
```
`az acr login` is valid for a few hours. If `docker push` says `unauthorized`, run it again.

### 7. Everything else · 🔁 Every deploy
```bash
terraform apply
terraform output dashboard_url
```
If the plan says the environment `will be created`, answer `no` and go back to step 5. After the import it should not.

### 8. Check · 🔁 Every deploy
- Open the dashboard URL. The first request can take 20–30 s (apps scale to zero when idle).
- Logs: `az containerapp logs show -n toystorey-backend -g rg-toystorey --follow`
- CD: **Actions → Deploy → Run workflow** should deploy both apps and end with ✅

## Updating the apps
After the first apply Terraform ignores the image (`lifecycle.ignore_changes`), CD owns it.
`.github/workflows/deploy.yml` builds and deploys on every push to `main` that changes `backend/` or `dashboard/`.
It can also be run by hand from the Actions tab. If the app is not deployed, or the Azure secrets are missing, the workflow skips.

By hand (from the repo root):
```bash
az acr login -n "$ACR"
docker build -t "$ACR.azurecr.io/backend:<git-sha>" -f backend/Dockerfile .
docker push "$ACR.azurecr.io/backend:<git-sha>"
az containerapp update -n toystorey-backend -g rg-toystorey --image "$ACR.azurecr.io/backend:<git-sha>"
```

## Secrets
The Snowflake password is a Container App secret. Terraform keeps it in the state file in plain text,
which is why state lives in the storage account and `*.tfstate*` and `terraform.tfvars` are gitignored.
Never commit them.

## Tear down
```bash
terraform destroy
```
This removes the app, the environment, the registry (with all images) and the GitHub identity's access.
The identity itself and the state storage (`rg-toystorey-tfstate`) stay, so the next deploy works without new GitHub secrets.

## Deploy again after a tear down
Only the 🔁 steps:
1. **Step 5**: create the environment with the CLI, check the mode, import
2. **Step 6**: registry and images
3. **Step 7**: `terraform apply`
4. **Step 8**: check

Delete `rg-toystorey-tfstate` by hand when the project is over.
