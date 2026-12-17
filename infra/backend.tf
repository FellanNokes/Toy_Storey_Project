# Remote state in an Azure Storage Account, so everyone in the team works on the same state.
# The values live in backend.hcl (see backend.hcl.example) and are passed in with:
#   terraform init -backend-config=backend.hcl
# The storage account is created once by hand, see README.md.
terraform {
  backend "azurerm" {}
}
