"""Reusable dependencies: current logged-in user and role guards."""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User, Role

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        payload = decode_token(token)
        user = db.get(User, int(payload["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or inactive")
    return user


def require_roles(*roles: Role):
    """Usage: Depends(require_roles(Role.admin))"""
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed for your role")
        return user
    return checker


# ---- vendor guards (Step 2) ----
from sqlalchemy import select  # noqa: E402
from app.models.vendor import Vendor, VendorStatus  # noqa: E402


def get_my_vendor(user: User = Depends(require_roles(Role.vendor)),
                  db: Session = Depends(get_db)) -> Vendor:
    vendor = db.scalar(select(Vendor).where(Vendor.user_id == user.id))
    if not vendor:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Create your store first")
    return vendor


def get_approved_vendor(vendor: Vendor = Depends(get_my_vendor)) -> Vendor:
    if vendor.status != VendorStatus.approved:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Your store is not approved yet")
    return vendor
