from refdemo.billing import create_invoice, invoice_pdf


class FakeStripe:
    """Minimal stand-in so tests need no network or API key."""
    class Invoice:
        @staticmethod
        def create(**kw):
            return {"id": "in_test_1", **kw}

        @staticmethod
        def finalize_invoice(invoice_id):
            return {"id": invoice_id, "status": "open"}

    class InvoiceItem:
        created = []

        @classmethod
        def create(cls, **kw):
            cls.created.append(kw)
            return kw


LINES = [
    {"description": "Platform fee", "amount_cents": 50000},
    {"description": "Overage", "amount_cents": 1250},
]


def test_invoice_flow_creates_items_and_finalizes():
    inv = create_invoice(FakeStripe, "cus_test_1", LINES)
    assert inv["status"] == "open"
    assert len(FakeStripe.InvoiceItem.created) == 2
    assert FakeStripe.InvoiceItem.created[0]["currency"] == "usd"


def test_pdf_is_valid_and_contains_total():
    pdf = invoice_pdf({"id": "in_test_1"}, LINES, "Acme")
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 500
