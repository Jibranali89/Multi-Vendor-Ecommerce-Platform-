"""Admin-only: platform stats, review vendors, view buyers."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import User, Role
from app.models.vendor import Vendor, VendorStatus
from app.models.product import Product
from app.models.category import Category
from app.models.order import Order, OrderStatus
from app.schemas.vendor import VendorAdminOut, VendorStatusUpdate
from app.schemas.user import UserOut

router = APIRouter(prefix="/admin", tags=["Admin"])

def to_admin_out(v: Vendor) -> VendorAdminOut:
    return VendorAdminOut(id=v.id, store_name=v.store_name, description=v.description,
                          gst_number=v.gst_number, commission_pct=float(v.commission_pct),
                          status=v.status, owner_name=v.user.full_name, owner_email=v.user.email)

@router.get("/stats")
def platform_stats(db: Session = Depends(get_db), admin=Depends(require_roles(Role.admin))):
    total_buyers = db.scalar(select(func.count(User.id)).where(User.role == Role.customer)) or 0
    total_vendors = db.scalar(select(func.count(Vendor.id))) or 0
    approved_vendors = db.scalar(select(func.count(Vendor.id)).where(Vendor.status == VendorStatus.approved)) or 0
    pending_vendors = db.scalar(select(func.count(Vendor.id)).where(Vendor.status == VendorStatus.pending)) or 0
    active_products = db.scalar(select(func.count(Product.id)).where(Product.is_active.is_(True))) or 0
    total_orders = db.scalar(select(func.count(Order.id))) or 0
    total_revenue = db.scalar(
        select(func.coalesce(func.sum(Order.total_amount), 0)).where(Order.status != OrderStatus.cancelled)
    ) or 0

    return {
        "total_buyers": total_buyers,
        "total_vendors": total_vendors,
        "approved_vendors": approved_vendors,
        "pending_vendors": pending_vendors,
        "active_products": active_products,
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
    }

@router.get("/buyers", response_model=List[UserOut])
def list_buyers(db: Session = Depends(get_db), admin=Depends(require_roles(Role.admin))):
    stmt = select(User).where(User.role == Role.customer).order_by(User.id.desc())
    return db.scalars(stmt).all()

@router.get("/vendors", response_model=List[VendorAdminOut])
def list_vendors(status: Optional[VendorStatus] = None, db: Session = Depends(get_db),
                 admin=Depends(require_roles(Role.admin))):
    stmt = select(Vendor).options(joinedload(Vendor.user)).order_by(Vendor.id.desc())
    if status:
        stmt = stmt.where(Vendor.status == status)
    return [to_admin_out(v) for v in db.scalars(stmt).unique()]

@router.patch("/vendors/{vendor_id}/status", response_model=VendorAdminOut)
def set_vendor_status(vendor_id: int, data: VendorStatusUpdate, db: Session = Depends(get_db),
                      admin=Depends(require_roles(Role.admin))):
    vendor = db.get(Vendor, vendor_id)
    if not vendor:
        raise HTTPException(404, "Vendor not found")
    vendor.status = data.status
    db.commit()
    db.refresh(vendor)
    return to_admin_out(vendor)
