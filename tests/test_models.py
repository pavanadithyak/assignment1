import pytest
from app.models import OrderModel, OrderItemModel, PaymentModel, StatusHistoryModel
from datetime import datetime

def test_valid_order():
    order = OrderModel(
        order_id=1,
        customer_id=1,
        status="PLACED",
        items=[OrderItemModel(sku="SKU1", qty=1, unit_price=10.0)],
        payments=[PaymentModel(amount=10.0, method="card", status="PAID", paid_at=datetime.now())],
        status_history=[StatusHistoryModel(old_status=None, new_status="PLACED", changed_at=datetime.now())],
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    assert order.status == "PLACED"

def test_invalid_qty():
    with pytest.raises(ValueError):
        OrderItemModel(sku="SKU1", qty=0, unit_price=10.0)

def test_invalid_status():
    with pytest.raises(ValueError):
        OrderModel(
            order_id=2,
            customer_id=1,
            status="INVALID",
            items=[],
            payments=[],
            status_history=[],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
