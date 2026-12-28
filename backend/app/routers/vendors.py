"""Vendor onboarding: apply for a store, see & update own store details."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_roles, get_my_vendor
from app.models.user import User, Role
from app.models.vendor import Vendor
from app.schemas.vendor import VendorApply, VendorUpdate, VendorOut

router = APIRouter(prefix="/vendors", tags=["Vendors"])


@router.post("/apply", response_model=VendorOut, status_code=201)
def apply(data: VendorApply, user: User = Depends(require_roles(Role.vendor)),
          db: Session = Depends(get_db)):
    if db.scalar(select(Vendor).where(Vendor.user_id == user.id)):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You already have a store")
    if db.scalar(select(Vendor).where(Vendor.store_name == data.store_name.strip())):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Store name already taken")
    vendor = Vendor(user_id=user.id, store_name=data.store_name.strip(),
                    description=data.description, gst_number=data.gst_number)  # status = pending
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


@router.get("/me", response_model=VendorOut)
def my_store(vendor: Vendor = Depends(get_my_vendor)):
    return vendor


@router.put("/me", response_model=VendorOut)
def update_my_store(data: VendorUpdate, vendor: Vendor = Depends(get_my_vendor),
                    db: Session = Depends(get_db)):
    if data.store_name is not None:
        clean_name = data.store_name.strip()
        taken = db.scalar(
            select(Vendor).where(Vendor.store_name == clean_name, Vendor.id != vendor.id)
        )
        if taken:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Store name already taken")
        vendor.store_name = clean_name
    if data.description is not None:
        vendor.description = data.description.strip() or None
    if data.gst_number is not None:
        vendor.gst_number = data.gst_number.strip() or None
    db.commit()
    db.refresh(vendor)
    return vendor
