import pytest
from app.consumer import upsert_order
from app.db import SessionLocal
import json

@pytest.fixture
def session():
    s = SessionLocal()
    yield s
    s.close()

def test_idempotent_upsert(session):
    event = {
        "order_id": 123,
        "customer_id": 1,
        "status": "PLACED",
        "items": [{"sku": "SKU1", "qty": 1, "unit_price": 10.0}],
        "payments": [{"amount": 10.0, "method": "card", "status": "PAID", "paid_at": None}],
        "status_history": [{"old_status": None, "new_status": "PLACED", "changed_at": None}],
        "created_at": None,
        "updated_at": None
    }
    upsert_order(session, event)
    upsert_order(session, event)  # Should not duplicate
    # Add assertions as needed
