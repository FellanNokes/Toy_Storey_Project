# FastAPI backend. Internal ingress: only reachable from apps in the same environment (the dashboard).
resource "azurerm_container_app" "backend" {
  name                         = "${var.project_name}-backend"
  resource_group_name          = azurerm_resource_group.rg.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.acr_pull.id]
  }

  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.acr_pull.id
  }

  secret {
    name  = "snowflake-password"
    value = var.snowflake_password
  }

  template {
    min_replicas = 0
    max_replicas = 1

    container {
      name   = "backend"
      image  = "${azurerm_container_registry.acr.login_server}/backend:${var.image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "SNOWFLAKE_ACCOUNT"
        value = var.snowflake_account
      }
      env {
        name  = "SNOWFLAKE_USER"
        value = var.snowflake_user
      }
      env {
        name        = "SNOWFLAKE_PASSWORD"
        secret_name = "snowflake-password"
      }
      env {
        name  = "SNOWFLAKE_WAREHOUSE"
        value = var.snowflake_warehouse
      }
      env {
        name  = "SNOWFLAKE_DATABASE"
        value = var.snowflake_database
      }
      env {
        name  = "SNOWFLAKE_ROLE"
        value = var.snowflake_role
      }
      env {
        name  = "MARTS_SCHEMA"
        value = var.marts_schema
      }

      liveness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
      }
    }
  }

  ingress {
    external_enabled = false
    target_port      = 8000
    transport        = "auto"

    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  lifecycle {
    ignore_changes = [template[0].container[0].image] # CD owns the image after the first apply
  }

  depends_on = [azurerm_role_assignment.acr_pull] # the role must exist before the first pull
}
