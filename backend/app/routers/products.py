"""Products: public browsing + vendor CRUD (a vendor can only touch OWN products)."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.deps import get_my_vendor, get_approved_vendor
from app.models.category import Category
from app.models.product import Product
from app.models.vendor import Vendor, VendorStatus
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut

router = APIRouter(prefix="/products", tags=["Products"])


def to_out(p: Product) -> ProductOut:
    cat_label = (
        f"{p.category.parent.name} › {p.category.name}"
        if p.category and p.category.parent
        else p.category.name
    )
    return ProductOut(id=p.id, title=p.title, brand=p.brand, description=p.description,
                      price=float(p.price), stock=p.stock, image_url=p.image_url,
                      is_active=p.is_active, category_id=p.category_id, category_name=cat_label,
                      vendor_id=p.vendor_id, vendor_name=p.vendor.store_name,
                      created_at=p.created_at)


def _with_names():
    return (joinedload(Product.vendor), joinedload(Product.category).joinedload(Category.parent))


# ---------------- public ----------------
@router.get("/brands", response_model=List[str])
def list_brands(db: Session = Depends(get_db)):
    """Returns distinct active brands for customer filtering."""
    stmt = (select(Product.brand).join(Vendor, Product.vendor_id == Vendor.id)
            .where(Product.is_active.is_(True), Vendor.status == VendorStatus.approved,
                   Product.brand.is_not(None), Product.brand != "")
            .distinct().order_by(Product.brand))
    return [b for b in db.scalars(stmt).all() if b]


@router.get("", response_model=List[ProductOut])
def list_products(category_id: Optional[int] = None, brand: Optional[str] = None,
                  q: Optional[str] = None, limit: int = Query(50, ge=1, le=100),
                  offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    """Only active products of APPROVED vendors are visible to customers."""
    stmt = (select(Product).join(Vendor, Product.vendor_id == Vendor.id)
            .where(Product.is_active.is_(True), Vendor.status == VendorStatus.approved)
            .options(*_with_names()).order_by(Product.id.desc()).limit(limit).offset(offset))
    if category_id:
        child_ids = db.scalars(select(Category.id).where(Category.parent_id == category_id)).all()
        target_ids = [category_id, *child_ids]
        stmt = stmt.where(Product.category_id.in_(target_ids))
    if brand:
        stmt = stmt.where(func.lower(Product.brand) == brand.strip().lower())
    if q:
        like = "%" + q + "%"
        stmt = stmt.where(or_(Product.title.ilike(like), Product.description.ilike(like), Product.brand.ilike(like)))
    return [to_out(p) for p in db.scalars(stmt).unique()]


# ---------------- vendor (must be declared before /{product_id}) ----------------
@router.get("/mine", response_model=List[ProductOut])
def my_products(vendor: Vendor = Depends(get_my_vendor), db: Session = Depends(get_db)):
    stmt = (select(Product).where(Product.vendor_id == vendor.id)
            .options(*_with_names()).order_by(Product.id.desc()))
    return [to_out(p) for p in db.scalars(stmt).unique()]


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.scalar(select(Product).join(Vendor, Product.vendor_id == Vendor.id)
                  .where(Product.id == product_id, Product.is_active.is_(True),
                         Vendor.status == VendorStatus.approved).options(*_with_names()))
    if not p:
        raise HTTPException(404, "Product not found")
    return to_out(p)


@router.post("", response_model=ProductOut, status_code=201)
def create_product(data: ProductCreate, vendor: Vendor = Depends(get_approved_vendor),
                   db: Session = Depends(get_db)):
    if not db.get(Category, data.category_id):
        raise HTTPException(400, "Invalid category")
    payload = data.model_dump()
    if payload.get("brand"):
        payload["brand"] = payload["brand"].strip()
    p = Product(vendor_id=vendor.id, **payload)
    db.add(p)
    db.commit()
    p = db.scalar(select(Product).where(Product.id == p.id).options(*_with_names()))
    return to_out(p)


def _own_product(db: Session, vendor: Vendor, product_id: int) -> Product:
    p = db.scalar(select(Product).where(Product.id == product_id, Product.vendor_id == vendor.id)
                  .options(*_with_names()))
    if not p:
        raise HTTPException(404, "Product not found")
    return p


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductUpdate, vendor: Vendor = Depends(get_approved_vendor),
                   db: Session = Depends(get_db)):
    p = _own_product(db, vendor, product_id)
    changes = data.model_dump(exclude_unset=True)
    if "category_id" in changes and not db.get(Category, changes["category_id"]):
        raise HTTPException(400, "Invalid category")
    if "brand" in changes and changes["brand"] is not None:
        changes["brand"] = changes["brand"].strip() or None
    for field, value in changes.items():
        setattr(p, field, value)
    db.commit()
    p = _own_product(db, vendor, product_id)
    return to_out(p)


@router.delete("/{product_id}")
def delete_product(product_id: int, vendor: Vendor = Depends(get_approved_vendor),
                   db: Session = Depends(get_db)):
    """Soft delete: hidden from the shop but kept for order history."""
    p = _own_product(db, vendor, product_id)
    p.is_active = False
    db.commit()
    return {"detail": "Product removed"}
