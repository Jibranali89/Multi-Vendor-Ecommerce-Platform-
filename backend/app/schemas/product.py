from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


def _check_url(v):
    if v is None or v == "":
        return None
    if not v.startswith(("http://", "https://")):
        raise ValueError("Image URL must start with http:// or https://")
    return v


class ProductCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    brand: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category_id: int
    image_url: Optional[str] = Field(default=None, max_length=500)

    _v = field_validator("image_url")(_check_url)


class ProductUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=255)
    brand: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    stock: Optional[int] = Field(default=None, ge=0)
    category_id: Optional[int] = None
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = None

    _v = field_validator("image_url")(_check_url)


class ProductOut(BaseModel):
    id: int
    title: str
    brand: Optional[str] = None
    description: Optional[str] = None
    price: float
    stock: int
    image_url: Optional[str] = None
    is_active: bool
    category_id: int
    category_name: str
    vendor_id: int
    vendor_name: str
    created_at: Optional[datetime] = None
