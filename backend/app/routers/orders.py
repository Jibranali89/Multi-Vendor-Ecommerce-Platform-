"""Multi-vendor checkout, buyer order history & vendor order fulfillment."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.deps import get_current_user, get_my_vendor
from app.models.user import User
from app.models.vendor import Vendor, VendorStatus
from app.models.product import Product
from app.models.order import Order, OrderItem, OrderStatus
from app.schemas.order import CheckoutIn, OrderOut, OrderItemOut, OrderStatusUpdate

router = APIRouter(prefix="/orders", tags=["Orders"])

def _to_out(o: Order) -> OrderOut:
    return OrderOut(
        id=o.id,
        buyer_id=o.buyer_id,
        buyer_name=o.buyer.full_name,
        buyer_email=o.buyer.email,
        vendor_id=o.vendor_id,
        vendor_name=o.vendor.store_name,
        total_amount=float(o.total_amount),
        status=o.status,
        payment_method=o.payment_method,
        shipping_address=o.shipping_address,
        created_at=o.created_at,
        items=[
            OrderItemOut(
                product_id=it.product_id,
                product_title=it.product_title,
                quantity=it.quantity,
                unit_price=float(it.unit_price),
            )
            for it in o.items
        ],
    )

def _order_opts():
    return (joinedload(Order.buyer), joinedload(Order.vendor), joinedload(Order.items))

@router.post("/checkout", response_model=List[OrderOut], status_code=201)
def checkout(data: CheckoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Splits cart items by vendor, deducts stock atomically, and creates per-vendor orders."""
    by_vendor: dict[int, list[tuple[Product, int]]] = {}

    for line in data.items:
        product = db.scalar(
            select(Product).options(joinedload(Product.vendor)).where(Product.id == line.product_id)
        )
        if not product or not product.is_active or product.vendor.status != VendorStatus.approved:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Product #{line.product_id} is unavailable")
        if product.stock < line.quantity:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Only {product.stock} unit(s) left for '{product.title}'",
            )
        by_vendor.setdefault(product.vendor_id, []).append((product, line.quantity))

    created_ids = []
    for vendor_id, pairs in by_vendor.items():
        subtotal = sum(float(p.price) * qty for p, qty in pairs)
        order = Order(
            buyer_id=user.id,
            vendor_id=vendor_id,
            total_amount=subtotal,
            status=OrderStatus.pending,
            payment_method=data.payment_method,
            shipping_address=data.shipping_address.strip(),
        )
        db.add(order)
        db.flush()

        for p, qty in pairs:
            p.stock -= qty
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=p.id,
                    product_title=p.title,
                    quantity=qty,
                    unit_price=float(p.price),
                )
            )
        created_ids.append(order.id)

    db.commit()
    orders = db.scalars(
        select(Order).where(Order.id.in_(created_ids)).options(*_order_opts()).order_by(Order.id.desc())
    ).unique().all()
    return [_to_out(o) for o in orders]

@router.get("/mine", response_model=List[OrderOut])
def my_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(Order).where(Order.buyer_id == user.id)
        .options(*_order_opts()).order_by(Order.id.desc())
    )
    return [_to_out(o) for o in db.scalars(stmt).unique().all()]

@router.get("/vendor", response_model=List[OrderOut])
def vendor_orders(vendor: Vendor = Depends(get_my_vendor), db: Session = Depends(get_db)):
    stmt = (
        select(Order).where(Order.vendor_id == vendor.id)
        .options(*_order_opts()).order_by(Order.id.desc())
    )
    return [_to_out(o) for o in db.scalars(stmt).unique().all()]

@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, data: OrderStatusUpdate,
                        vendor: Vendor = Depends(get_my_vendor), db: Session = Depends(get_db)):
    order = db.scalar(
        select(Order).where(Order.id == order_id, Order.vendor_id == vendor.id).options(*_order_opts())
    )
    if not order:
        raise HTTPException(404, "Order not found")
    order.status = data.status
    db.commit()
    order = db.scalar(select(Order).where(Order.id == order_id).options(*_order_opts()))
    return _to_out(order)

