<div align="center">

# HIPAA-minded GCP + Firebase Reference Demo

**Tenant isolation, encryption, audit trails, verifiable exports and invoicing for a multi-tenant health-data platform.**

![Terraform](https://img.shields.io/badge/Terraform-project--per--tenant-7B42BC?logo=terraform&logoColor=white)
![Google Cloud](https://img.shields.io/badge/GCP-KMS%20%7C%20Audit%20Logs%20%7C%20Budgets-4285F4?logo=googlecloud&logoColor=white)
![Firebase](https://img.shields.io/badge/Firestore-default--deny%20rules-FFCA28?logo=firebase&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-6%20passing-4ADE80)

</div>

---

## The idea in one picture

```mermaid
flowchart LR
  subgraph Org["GCP folder"]
    direction TB
    subgraph T1["Tenant A project"]
      A_KMS[("Own KMS key")]
      A_SA["Least-privilege service account"]
      A_FS[("Firestore\ndefault-deny, append-only")]
    end
    subgraph T2["Tenant B project"]
      B_KMS[("Own KMS key")]
      B_SA["Least-privilege service account"]
      B_FS[("Firestore\ndefault-deny, append-only")]
    end
  end
  T1 -- "audit logs" --> LOG[("Central audit log bucket")]
  T2 -- "audit logs" --> LOG
  T1 -. "budget alerts" .-> FIN["Billing budgets"]
  T2 -. "budget alerts" .-> FIN
  A_FS --> EXP["Checksummed, schema-versioned export"]
  EXP --> INV["Stripe invoice + PDF report"]
```

One Terraform module call per tenant gives each customer its own project, its own encryption key and its own blast radius.

## What is inside

| Layer | What it does | Where |
|---|---|---|
| **Tenant isolation** | A dedicated GCP project per tenant, created by one module call | `terraform/modules/tenant` |
| **API allow-list** | Only the services you name are enabled. The list is a variable on purpose, because HIPAA BAA coverage must be checked against Google's current documentation | `variables.tf` |
| **Encryption** | A per-tenant Cloud KMS key ring and key with rotation | `main.tf` |
| **Least privilege** | A dedicated service account with only the roles you grant | `main.tf` |
| **Audit trail** | A log sink that ships each tenant's audit logs to one central bucket | `main.tf` |
| **Cost control** | A billing budget per tenant | `main.tf` |
| **Data access rules** | Firestore rules that deny everything by default, scope reads to the tenant, and make records append-only (corrections are new documents) | `firebase/firestore.rules` |
| **Verifiable exports** | JSONL export with schema validation, a SHA-256 manifest and a verify step. Additive columns are allowed, breaking changes are not | `python/refdemo/export.py` |
| **Billing** | Stripe invoice flow with an injected client (easy to test) and a PDF invoice report | `python/refdemo/billing.py` |

## Quick start

```bash
# Python parts (tests run locally, no cloud account needed)
cd python
pip install pytest reportlab
python -m pytest -q          # 6 passed

# Terraform parts
cd terraform/modules/tenant
terraform init -backend=false
terraform validate
```

Add a tenant by adding one `module "tenant"` block in `terraform/envs/example/main.tf`. State is kept per tenant with workspaces.

## Design choices worth a look

- **Default-deny first.** Firestore rules start from `allow read, write: if false` and open only what a tenant needs.
- **Append-only records.** Updates and deletes are refused, so history cannot be quietly rewritten.
- **Dependency injection for Stripe.** The invoice code takes a client object, so tests never touch the network.
- **Exports you can prove.** Every export carries a checksum manifest, so a recipient can confirm nothing changed in transit.
- **BAA scope as a variable.** The module never assumes which Google products are covered. You decide, from the current BAA.

## Honest status

This is reference code. It has not been run against a live GCP project, a live Firebase project under a BAA, or a live Stripe account. The Python parts are tested locally. The Terraform module is written and reviewed but should be checked with `terraform validate` and `plan` in your own environment before use. Nothing here is legal or compliance advice.

## Layout

```
terraform/
  modules/tenant/     project, API allow-list, KMS, service account, audit sink, budget
  envs/example/       one module call per tenant
firebase/
  firestore.rules     default-deny, tenant-scoped, append-only
python/
  refdemo/            export.py, billing.py
  tests/              pytest suite
```

---

<div align="center">

Built by [Asif Hazrat](https://github.com/ahazrat), data engineer. 15+ years across healthcare, airline and consumer data platforms.

</div>
