"""Register, email verification, login, profile edit, and password change endpoints."""
import time
import jwt
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.mailer import send_verification_email
from app.core.security import (hash_password, verify_password, create_access_token,
                               create_verify_token, decode_token)
from app.models.user import User, Role
from app.schemas.user import (UserCreate, UserOut, ProfileUpdate, PasswordChangeIn,
                              Token, VerifyIn, ResendIn, MessageOut)

router = APIRouter(prefix="/auth", tags=["Auth"])

RESEND_COOLDOWN = 60            # seconds between emails to the same address
_last_sent = {}                 # email -> time (in memory; use Redis if you run many workers)

def _queue_verification_email(background: BackgroundTasks, user: User):
    link = settings.FRONTEND_URL.rstrip("/") + "/?verify=" + create_verify_token(user.id)
    background.add_task(send_verification_email, user.email, user.full_name, link)
    _last_sent[user.email] = time.time()

@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, background: BackgroundTasks, db: Session = Depends(get_db)):
    if data.role == Role.admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot self-register as admin")
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email already registered")
    user = User(email=data.email, password_hash=hash_password(data.password),
                full_name=data.full_name, phone=data.phone, role=data.role, is_verified=False)
    db.add(user)
    db.commit()
    db.refresh(user)
    _queue_verification_email(background, user)
    return user

@router.post("/verify", response_model=MessageOut)
def verify_email(data: VerifyIn, db: Session = Depends(get_db)):
    try:
        user_id = int(decode_token(data.token, expected_type="verify")["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This verification link is invalid or has expired")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This verification link is invalid or has expired")
    if user.is_verified:
        return MessageOut(detail="Email already verified. You can log in.")
    user.is_verified = True
    db.commit()
    return MessageOut(detail="Email verified successfully. You can now log in.")

@router.post("/resend-verification", response_model=MessageOut)
def resend_verification(data: ResendIn, background: BackgroundTasks, db: Session = Depends(get_db)):
    """Same answer whether or not the email exists, so nobody can probe which emails are registered."""
    if time.time() - _last_sent.get(data.email, 0) < RESEND_COOLDOWN:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Please wait a minute before requesting another email")
    _last_sent[data.email] = time.time()
    user = db.scalar(select(User).where(User.email == data.email))
    if user and not user.is_verified and user.is_active:
        _queue_verification_email(background, user)
    return MessageOut(detail="If this email is registered and not verified, a new link has been sent.")

@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account is disabled")
    if not user.is_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            "Email not verified. Please open the link we sent to your inbox.")
    return Token(access_token=create_access_token(user.id, user.role.value), role=user.role)

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@router.put("/me", response_model=UserOut)
def update_profile(data: ProfileUpdate, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    user.full_name = data.full_name.strip()
    user.phone = data.phone.strip() if data.phone else None
    db.commit()
    db.refresh(user)
    return user

@router.post("/change-password", response_model=MessageOut)
def change_password(data: PasswordChangeIn, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    if data.current_password == data.new_password:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "New password must be different from current password")
    user.password_hash = hash_password(data.new_password)
    db.commit()
    return MessageOut(detail="Password updated successfully.")
