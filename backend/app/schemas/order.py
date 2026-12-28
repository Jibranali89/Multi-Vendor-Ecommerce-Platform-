from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.order import OrderStatus

class CartItemIn(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=50)

class CheckoutIn(BaseModel):
    items: List[CartItemIn] = Field(min_length=1)
    shipping_address: str = Field(min_length=8, max_length=500)
    payment_method: str = Field(default="COD", max_length=40)

class OrderItemOut(BaseModel):
    product_id: int
    product_title: str
    quantity: int
    unit_price: float

class OrderOut(BaseModel):
    id: int
    buyer_id: int
    buyer_name: str
    buyer_email: str
    vendor_id: int
    vendor_name: str
    total_amount: float
    status: OrderStatus
    payment_method: str
    shipping_address: str
    created_at: Optional[datetime] = None
    items: List[OrderItemOut]

class OrderStatusUpdate(BaseModel):
    status: OrderStatus

