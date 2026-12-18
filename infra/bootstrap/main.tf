# Long-lived resources that survive `terraform destroy` of the main config.
# The resource group was created by hand together with the state storage (see ../README.md),
# so it is only read here.
data "azurerm_resource_group" "shared" {
  name = var.resource_group_name
}

data "azurerm_client_config" "current" {}

# The identity GitHub Actions logs in as. No password or secret: GitHub proves who it is with an OIDC token.
resource "azurerm_user_assigned_identity" "github" {
  name                = "toystorey-github-actions"
  resource_group_name = data.azurerm_resource_group.shared.name
  location            = var.location
}

# Trust tokens from workflows on the main branch of our repo, and nothing else
resource "azurerm_federated_identity_credential" "github_main" {
  name                      = "github-${var.github_branch}"
  resource_group_name       = data.azurerm_resource_group.shared.name
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = "repo:${var.github_repository}:ref:refs/heads/${var.github_branch}"
}

# Reader on this group is enough to log in even when the app is destroyed.
# The real permissions are given by the main config (see ../github-identity.tf).
resource "azurerm_role_assignment" "github_reader" {
  scope                = data.azurerm_resource_group.shared.id
  role_definition_name = "Reader"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
}
