# One identity that both container apps use to pull their images from ACR
resource "azurerm_user_assigned_identity" "acr_pull" {
  name                = "${var.project_name}-acr-pull"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
}

resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.acr_pull.principal_id
}
