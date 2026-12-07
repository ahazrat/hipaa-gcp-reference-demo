# HIPAA-oriented GCP and Firebase reference demo

A small reference implementation of three patterns: project-per-tenant provisioning
with Terraform, Stripe invoicing with an automated PDF report, and a checksummed,
schema-versioned export. Written Dec 2026 as practice material.

## What it is and is not
- Reference code, not a production system. It has not been run against a live GCP
  project, a live Firebase project under a BAA, or a live Stripe account.
- Terraform was not installed where this was written, so the module has not been
  validated with `terraform validate` or `plan`. Treat it as a reviewed draft.
- The `allowed_apis` list is a variable on purpose. Which Google products are covered
  by the HIPAA BAA must be checked against Google's current documentation.
- The Python parts have tests that run locally: `cd python && pytest`.

## Layout
- `terraform/modules/tenant`: project per tenant, API allow-list, per-tenant KMS key,
  least-privilege service account, central audit log sink, budget alerts.
- `terraform/envs/example`: one module call per tenant, per-tenant state via workspaces.
- `firebase/firestore.rules`: default-deny, tenant-scoped, append-only sample rules.
- `python/refdemo/export.py`: schema-validated export with SHA-256 manifest.
- `python/refdemo/billing.py`: Stripe invoice flow (client injected) and PDF report.
