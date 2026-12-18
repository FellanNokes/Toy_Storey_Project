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
| `outputs.tf` | Names and URLs |

## First time setup

### 0. Requirements
- Azure CLI and Terraform installed, `az login`, `az account set --subscription <id>`
- Register the resource providers once per subscription:
  ```bash
  az provider register --namespace Microsoft.App
  az provider register --namespace Microsoft.OperationalInsights
  az provider register --namespace Microsoft.ContainerRegistry
  ```

### 1. Remote state (once, by one person)
```bash
az group create -n rg-toystorey-tfstate -l switzerlandnorth
az storage account create -n sttoystoreytfstate -g rg-toystorey-tfstate -l switzerlandnorth --sku Standard_LRS --allow-blob-public-access false
az storage container create -n tfstate --account-name sttoystoreytfstate --auth-mode login
```
Everyone who runs Terraform needs the role **Storage Blob Data Contributor** on the storage account.
The storage account name must be globally unique, change it if it is taken (and in `backend.hcl`).

### 2. Config files (gitignored)
```bash
cp backend.hcl.example backend.hcl
cp terraform.tfvars.example terraform.tfvars   # fill in the Snowflake values
```

### 3. Init
```bash
terraform init -backend-config=backend.hcl
terraform validate
```

### 4. Create the environment first and check it is not express
```bash
terraform apply -target=azurerm_container_app_environment.env
az containerapp env show -n toystorey-cae -g rg-toystorey --query properties.environmentMode -o tsv
```
It must **not** say `Express`. The mode can never change, so if it does:
```bash
terraform destroy -target=azurerm_container_app_environment.env
az containerapp env create -n toystorey-cae -g rg-toystorey -l switzerlandnorth \
  --logs-workspace-id <id> --logs-workspace-key <key> --enable-workload-profiles
# (newer CLI versions: --environment-mode WorkloadProfiles, as in the earlier project)
terraform import azurerm_container_app_environment.env <environment resource id>
```

### 5. Registry and identity, then push the images
The container apps can only be created when their images exist in ACR.
```bash
terraform apply -target=azurerm_role_assignment.acr_pull
ACR=$(terraform output -raw acr_name)

# from the repo root
cd ..
az acr build -r $ACR -t backend:latest -f backend/Dockerfile .
az acr build -r $ACR -t dashboard:latest -f dashboard/Dockerfile .
cd infra
```
`az acr build` builds in Azure, so it does not matter if your laptop is ARM or x86.

### 6. Everything else
```bash
terraform apply
terraform output dashboard_url
```

### 7. Check
- Open the dashboard URL. The first request can take 20–30 s (apps scale to zero when idle).
- Logs: `az containerapp logs show -n toystorey-backend -g rg-toystorey --follow`

## Updating the apps
After the first apply Terraform ignores the image (`lifecycle.ignore_changes`), CD owns it:
```bash
az acr build -r $ACR -t backend:<git-sha> -f backend/Dockerfile .
az containerapp update -n toystorey-backend -g rg-toystorey --image $ACR.azurecr.io/backend:<git-sha>
```

## Secrets
The Snowflake password is a Container App secret. Terraform keeps it in the state file in plain text,
which is why state lives in the storage account and `*.tfstate*` and `terraform.tfvars` are gitignored.
Never commit them.

## Tear down
```bash
terraform destroy
```
The state storage account (`rg-toystorey-tfstate`) is not managed by Terraform, delete it by hand when the project is over.
