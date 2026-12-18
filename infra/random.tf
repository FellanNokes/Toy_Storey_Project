# Short suffix for names that must be globally unique (the container registry)
resource "random_string" "suffix" {
  length  = 6
  special = false
  upper   = false
}
