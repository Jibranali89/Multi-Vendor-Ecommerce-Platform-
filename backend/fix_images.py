"""Automatically clears any broken unsplash/dummyjson URLs across all products."""
from sqlalchemy import select
from app.core.database import SessionLocal
from app.models.product import Product

def fix_all_broken_urls():
    db = SessionLocal()
    try:
        products = db.scalars(select(Product)).all()
        count = 0
        for p in products:
            if p.image_url and ("unsplash.com" in p.image_url or "dummyjson.com" in p.image_url or "wikimedia.org" in p.image_url):
                p.image_url = None
                count += 1
        db.commit()
        print(f"✅ Cleaned {count} broken image URLs! Your vendor-uploaded images are untouched.")
    finally:
        db.close()

if __name__ == "__main__":
    fix_all_broken_urls()

