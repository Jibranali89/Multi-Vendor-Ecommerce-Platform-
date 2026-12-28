import re
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import Role
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryOut

router = APIRouter(prefix="/categories", tags=["Categories"])


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _to_out(c: Category) -> CategoryOut:
    return CategoryOut(
        id=c.id,
        name=c.name,
        slug=c.slug,
        parent_id=c.parent_id,
        parent_name=c.parent.name if c.parent else None,
    )


@router.get("", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    cats = db.scalars(
        select(Category).options(joinedload(Category.parent)).order_by(Category.parent_id.is_not(None), Category.name)
    ).unique().all()
    return [_to_out(c) for c in cats]


@router.post("", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryCreate, db: Session = Depends(get_db),
                    admin=Depends(require_roles(Role.admin))):
    parent = None
    if data.parent_id is not None:
        parent = db.get(Category, data.parent_id)
        if not parent:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Parent category not found")
        if parent.parent_id is not None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Sub-category ke andar sub-category nahi ban sakti")

    base_slug = slugify(f"{parent.name}-{data.name}" if parent else data.name)
    exists = db.scalar(select(Category).where(Category.slug == base_slug))
    if exists:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Category already exists")

    cat = Category(name=data.name.strip(), slug=base_slug, parent_id=data.parent_id)
    db.add(cat)
    db.commit()
    cat = db.scalar(select(Category).where(Category.id == cat.id).options(joinedload(Category.parent)))
    return _to_out(cat)
