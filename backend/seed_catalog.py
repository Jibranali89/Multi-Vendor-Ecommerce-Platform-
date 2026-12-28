"""Safe migration + Flipkart-style categories, sub-categories & sample products seeder."""
import re
from sqlalchemy import text, select, inspect
from app.core.database import engine, SessionLocal
from app.models.category import Category
from app.models.product import Product
from app.models.vendor import Vendor, VendorStatus


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def migrate_categories_table():
    inspector = inspect(engine)
    cols = [c["name"] for c in inspector.get_columns("categories")]
    with engine.begin() as conn:
        if "parent_id" not in cols:
            conn.execute(text("ALTER TABLE categories ADD COLUMN parent_id INT NULL"))
            conn.execute(text("ALTER TABLE categories ADD CONSTRAINT fk_cat_parent FOREIGN KEY (parent_id) REFERENCES categories(id)"))
            print("✅ Added parent_id column to categories table.")
        else:
            print("ℹ️ parent_id column already exists.")


CATALOG = {
    "Fashion": ["Footwear", "Men's Clothing", "Women's Wear", "Watches & Bags"],
    "Electronics": ["Mobiles", "Laptops", "Headphones & Audio", "Smartwatches"],
    "Sports": ["Running & Shoes", "Gym & Fitness", "Cricket & Outdoor"],
    "Home": ["Kitchen & Dining", "Home Decor", "Lighting"],
}

SAMPLE_PRODUCTS = [
    ("Fashion", "Footwear", "Puma Smash Casual Sneakers", "Lightweight everyday sneakers with cushioned sole", 2499.0, 15, "https://unsplash.com"),
    ("Fashion", "Men's Clothing", "Classic Cotton Polo T-Shirt", "100% breathable cotton slim-fit polo", 899.0, 25, "https://unsplash.com"),
    ("Electronics", "Mobiles", "5G Smartphone Pro (128GB)", "AMOLED display, 50MP camera, fast charging", 18999.0, 10, "https://unsplash.com"),
    ("Electronics", "Headphones & Audio", "Wireless Noise Cancelling Headphones", "40-hour battery life with deep bass", 3499.0, 20, "https://unsplash.com"),
    ("Electronics", "Laptops", "UltraBook 14-inch Core i5", "16GB RAM, 512GB SSD, lightweight metal body", 52999.0, 6, "https://unsplash.com"),
    ("Home", "Kitchen & Dining", "Stainless Steel Insulated Flask 1L", "Keeps beverages hot or cold for 24 hours", 699.0, 30, "https://unsplash.com"),
]


def seed():
    migrate_categories_table()
    db = SessionLocal()
    try:
        cat_map = {}
        for main_name, subs in CATALOG.items():
            main_cat = db.scalar(select(Category).where(Category.name == main_name, Category.parent_id.is_(None)))
            if not main_cat:
                main_cat = Category(name=main_name, slug=slugify(main_name), parent_id=None)
                db.add(main_cat)
                db.commit()
                db.refresh(main_cat)
            cat_map[(main_name, None)] = main_cat

            for sub_name in subs:
                sub_slug = slugify(f"{main_name}-{sub_name}")
                sub_cat = db.scalar(select(Category).where(Category.slug == sub_slug))
                if not sub_cat:
                    sub_cat = Category(name=sub_name, slug=sub_slug, parent_id=main_cat.id)
                    db.add(sub_cat)
                    db.commit()
                    db.refresh(sub_cat)
                cat_map[(main_name, sub_name)] = sub_cat

        vendor = db.scalar(select(Vendor).where(Vendor.status == VendorStatus.approved))
        if vendor:
            for main_name, sub_name, title, desc, price, stock, img in SAMPLE_PRODUCTS:
                exists = db.scalar(select(Product).where(Product.title == title, Product.vendor_id == vendor.id))
                if not exists:
                    target_cat = cat_map[(main_name, sub_name)]
                    db.add(Product(
                        vendor_id=vendor.id,
                        category_id=target_cat.id,
                        title=title,
                        description=desc,
                        price=price,
                        stock=stock,
                        image_url=img,
                        is_active=True,
                    ))
            db.commit()
            print(f"✅ Sample products added under vendor: {vendor.store_name}")
        else:
            print("⚠️ No approved vendor found, categories & sub-categories added successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()

