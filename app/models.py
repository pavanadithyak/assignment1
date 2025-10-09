from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from app.db import Base
from datetime import datetime

# --- SQLAlchemy ORM Models ---
class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    orders = relationship('Order', back_populates='customer')

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    customer = relationship('Customer', back_populates='orders')
    items = relationship('OrderItem', back_populates='order')
    payments = relationship('Payment', back_populates='order')
    status_history = relationship('StatusHistory', back_populates='order')

class OrderItem(Base):
    __tablename__ = 'order_items'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    sku = Column(String, nullable=False)
    qty = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    order = relationship('Order', back_populates='items')

class Payment(Base):
    __tablename__ = 'payments'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    amount = Column(Float, nullable=False)
    method = Column(String, nullable=False)
    status = Column(String, nullable=False)
    paid_at = Column(DateTime)
    order = relationship('Order', back_populates='payments')

class StatusHistory(Base):
    __tablename__ = 'status_history'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    old_status = Column(String)
    new_status = Column(String, nullable=False)
    changed_at = Column(DateTime, default=datetime.utcnow)
    order = relationship('Order', back_populates='status_history')

# --- Pydantic Models for Validation ---
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class OrderItemModel(BaseModel):
    sku: str
    qty: int = Field(..., gt=0)
    unit_price: float = Field(..., ge=0)

class PaymentModel(BaseModel):
    amount: float = Field(..., ge=0)
    method: str
    status: str
    paid_at: Optional[datetime]

class StatusHistoryModel(BaseModel):
    old_status: Optional[str]
    new_status: str
    changed_at: Optional[datetime]

class OrderModel(BaseModel):
    order_id: int
    customer_id: int
    status: str
    items: List[OrderItemModel]
    payments: List[PaymentModel]
    status_history: List[StatusHistoryModel]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    @validator('status')
    def valid_status(cls, v):
        valid = ['PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'REFUNDED']
        if v not in valid:
            raise ValueError(f"Invalid status: {v}")
        return v

    @validator('status_history')
    def valid_transitions(cls, v):
        transitions = [sh.new_status for sh in v]
        allowed = ['PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'REFUNDED']
        for status in transitions:
            if status not in allowed:
                raise ValueError(f"Invalid status transition: {status}")
        return v
