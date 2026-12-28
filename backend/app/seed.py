"""Creates the first admin + default categories (and optional demo vendors/products).

Run from the backend folder:
    python -m app.seed            # admin + categories
    python -m app.seed --demo     # also 4 demo stores with 8 products

Admin login:  admin@shop.com / Admin@123   (change it! or set ADMIN_EMAIL / ADMIN_PASSWORD)
Demo vendors: vendor1@shop.com ... vendor4@shop.com / Vendor@123
"""
import os
import sys
from sqlalchemy import select
from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models import User, Role, Vendor, VendorStatus, Category, Product
from app.routers.categories import slugify

CATEGORIES = ["Electronics", "Fashion", "Home", "Books", "Beauty", "Sports"]

DEMO_STORES = [
    ("vendor1@shop.com", "SoundHub", [
        ("Wireless Headphones", "Electronics", 1499, 25, "Bluetooth 5.0, 30 hour battery, deep bass."),
        ("Smart Watch", "Electronics", 3499, 12, "Heart-rate, sleep tracking and 7 day battery.")]),
    ("vendor2@shop.com", "FitStep", [
        ("Running Shoes", "Fashion", 2299, 30, "Lightweight breathable shoes for daily runs."),
        ("Sunglasses", "Fashion", 899, 40, "UV400 protection, unisex frame.")]),
    ("vendor3@shop.com", "HomeNest", [
        ("Ceramic Mug Set", "Home", 599, 50, "Set of 4 microwave-safe mugs."),
        ("LED Desk Lamp", "Home", 749, 4, "Adjustable brightness, USB powered.")]),
    ("vendor4@shop.com", "BookBay", [
        ("Python Programming", "Books", 499, 60, "Beginner friendly guide with 100+ examples."),
        ("Travel Backpack", "Sports", 1199, 0, "35L water resistant backpack.")]),
]


def get_or_create_user(db, email, name, password, role):
    user = db.scalar(select(User).where(User.email == email))
    if not user:
        user = User(email=email, full_name=name, password_hash=hash_password(password),
                    role=role, is_verified=True)
        db.add(user)
        db.flush()
    return user


def run(demo=False):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        get_or_create_user(db, os.environ.get("ADMIN_EMAIL", "admin@shop.com"), "Site Admin",
                           os.environ.get("ADMIN_PASSWORD", "Admin@123"), Role.admin)
        for name in CATEGORIES:
            if not db.scalar(select(Category).where(Category.name == name)):
                db.add(Category(name=name, slug=slugify(name)))
        db.flush()

        if demo:
            for email, store, products in DEMO_STORES:
                user = get_or_create_user(db, email, store + " Owner", "Vendor@123", Role.vendor)
                vendor = db.scalar(select(Vendor).where(Vendor.user_id == user.id))
                if not vendor:
                    vendor = Vendor(user_id=user.id, store_name=store,
                                    description="Demo store", status=VendorStatus.approved)
                    db.add(vendor)
                    db.flush()
                for title, cat, price, stock, desc in products:
                    if not db.scalar(select(Product).where(Product.title == title)):
                        cat_id = db.scalar(select(Category.id).where(Category.name == cat))
                        db.add(Product(vendor_id=vendor.id, category_id=cat_id, title=title,
                                       description=desc, price=price, stock=stock))
        db.commit()
        print("Seed complete." + (" Demo stores and products added." if demo else ""))
    finally:
        db.close()


if __name__ == "__main__":
    run(demo="--demo" in sys.argv)
