"""Safely add brand column to products table and assign sample brands to existing items."""
from sqlalchemy import text, select, inspect
from app.core.database import engine, SessionLocal
from app.models.product import Product

DEFAULT_BRANDS = {
    "Puma Smash Casual Sneakers": "Puma",
    "Classic Cotton Polo T-Shirt": "Allen Solly",
    "5G Smartphone Pro (128GB)": "Samsung",
    "Wireless Noise Cancelling Headphones": "Sony",
    "UltraBook 14-inch Core i5": "Apple",
    "Stainless Steel Insulated Flask 1L": "Milton",
    "Cashew": "Nutraj",
    "Slippers": "Puma",
}

def migrate_brand():
    inspector = inspect(engine)
    cols = [c["name"] for c in inspector.get_columns("products")]
    with engine.begin() as conn:
        if "brand" not in cols:
            conn.execute(text("ALTER TABLE products ADD COLUMN brand VARCHAR(100) NULL"))
            print("✅ Added brand column to products table.")
        else:
            print("ℹ️ brand column already exists.")

    db = SessionLocal()
    try:
        products = db.scalars(select(Product)).all()
        for p in products:
            if not p.brand and p.title in DEFAULT_BRANDS:
                p.brand = DEFAULT_BRANDS[p.title]
        db.commit()
        print("✅ Assigned default brands to existing products.")
    finally:
        db.close()

if __name__ == "__main__":
    migrate_brand()

