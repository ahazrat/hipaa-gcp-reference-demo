"""Stripe invoice creation (test mode) plus an automated PDF report.

The Stripe client is injected, so tests run without network access.
Use a test key (sk_test_...) for any manual run; never commit keys.
"""
from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def create_invoice(client, customer_id: str, lines: list[dict]) -> dict:
    """Create a draft invoice with one item per line, then finalize it.

    `lines` items: {"description": str, "amount_cents": int}
    """
    invoice = client.Invoice.create(customer=customer_id, auto_advance=False)
    for line in lines:
        client.InvoiceItem.create(
            customer=customer_id,
            invoice=invoice["id"],
            description=line["description"],
            amount=line["amount_cents"],
            currency="usd",
        )
    return client.Invoice.finalize_invoice(invoice["id"])


def invoice_pdf(invoice: dict, lines: list[dict], tenant_name: str) -> bytes:
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, 720, f"Invoice {invoice['id']}")
    c.setFont("Helvetica", 11)
    c.drawString(72, 698, f"Tenant: {tenant_name}")
    y = 660
    total = 0
    for line in lines:
        c.drawString(72, y, line["description"])
        c.drawRightString(520, y, f"${line['amount_cents'] / 100:,.2f}")
        total += line["amount_cents"]
        y -= 20
    c.line(72, y + 10, 520, y + 10)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(72, y - 10, "Total")
    c.drawRightString(520, y - 10, f"${total / 100:,.2f}")
    c.save()
    return buf.getvalue()
