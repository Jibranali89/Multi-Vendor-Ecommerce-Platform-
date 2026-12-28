"""vendors table: a user with role 'vendor' owns one store, approved by admin."""
import enum
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, Numeric, Enum, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class VendorStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    suspended = "suspended"


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    store_name: Mapped[str] = mapped_column(String(150), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    gst_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    commission_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=10)
    status: Mapped[VendorStatus] = mapped_column(Enum(VendorStatus), default=VendorStatus.pending)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user = relationship("User")
    products = relationship("Product", back_populates="vendor")
