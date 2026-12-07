# One module call per tenant. State is kept per tenant by running each
# tenant in its own workspace or backend prefix, so drift checks are per tenant:
#   terraform workspace select tenant-acme && terraform plan -detailed-exitcode
locals {
  tenants = toset(["acme", "globex"])
}

module "tenant" {
  for_each           = local.tenants
  source             = "../../modules/tenant"
  tenant_id          = each.value
  folder_id          = var.folder_id
  billing_account    = var.billing_account
  central_log_bucket = var.central_log_bucket
  allowed_apis       = var.allowed_apis
}

variable "folder_id" { type = string }
variable "billing_account" { type = string }
variable "central_log_bucket" { type = string }
variable "allowed_apis" { type = list(string) }
