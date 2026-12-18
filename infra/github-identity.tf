# The GitHub Actions identity lives in infra/bootstrap and survives destroy.
# Its permissions on the app live here, so they disappear with the app and come back with it.
data "azurerm_user_assigned_identity" "github" {
  name                = var.github_identity_name
  resource_group_name = var.github_identity_resource_group
}

# Build images in ACR (az acr build) and update the container apps
resource "azurerm_role_assignment" "github_contributor" {
  scope                = azurerm_resource_group.rg.id
  role_definition_name = "Contributor"
  principal_id         = data.azurerm_user_assigned_identity.github.principal_id
}
