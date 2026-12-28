from typing import Optional
from pydantic import BaseModel, Field
from app.models.vendor import VendorStatus


class VendorApply(BaseModel):
    store_name: str = Field(min_length=3, max_length=150)
    description: Optional[str] = None
    gst_number: Optional[str] = Field(default=None, max_length=20)


class VendorUpdate(BaseModel):
    store_name: Optional[str] = Field(default=None, min_length=3, max_length=150)
    description: Optional[str] = None
    gst_number: Optional[str] = Field(default=None, max_length=20)


class VendorOut(BaseModel):
    id: int
    store_name: str
    description: Optional[str] = None
    gst_number: Optional[str] = None
    commission_pct: float
    status: VendorStatus
    model_config = {"from_attributes": True}


class VendorAdminOut(VendorOut):
    owner_name: str
    owner_email: str


class VendorStatusUpdate(BaseModel):
    status: VendorStatus
