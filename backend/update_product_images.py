"""Sets short, offline-safe SVG badge images (<320 chars) for all seeded products."""
import urllib.parse
from sqlalchemy import select
from app.core.database import SessionLocal
from app.models.product import Product

BADGES = [
    (("phone", "redmi", "oneplus", "tab"), "#DBEAFE", "📱"),
    (("laptop", "vivobook", "ideapad"), "#E0E7FF", "💻"),
    (("mouse", "keyboard"), "#EDE9FE", "⌨️"),
    (("watch", "smartwatch"), "#FCE7F3", "⌚"),
    (("headphone", "jbl"), "#FAE8FF", "🎧"),
    (("camera", "canon"), "#F3E8FF", "📷"),
    (("speaker", "echo"), "#E0F2FE", "🔊"),
    (("shoe", "nike", "sneaker"), "#FEF3C7", "👟"),
    (("jean", "kurti", "kurta", "shirt"), "#FFE4E6", "👕"),
    (("sunglass", "aviator"), "#FEF9C3", "🕶️"),
    (("backpack", "wildcraft"), "#FFEDD5", "🎒"),
    (("cookware", "container", "flask"), "#DCFCE7", "🍳"),
    (("vase", "bulb", "bedsheet", "chair"), "#D1FAE5", "🏠"),
    (("fryer", "purifier"), "#CCFBF1", "🔌"),
    (("serum", "parfum", "hair"), "#FCE7F3", "💄"),
    (("atomic", "python", "data structures"), "#E0E7FF", "📚"),
    (("dumbbell", "yoga", "cricket", "helmet"), "#FEF3C7", "⚽"),
    (("almond", "saffron", "tea", "cookies", "cashew"), "#ECFCCB", "🛒"),
]

def _get_badge(title: str):
    low = title.lower()
    for keys, bg, icon in BADGES:
        if any(k in low for k in keys):
            return bg, icon
    return "#F1F5F9", "🛍️"

def run():
    db = SessionLocal()
    try:
        updated = 0
        for p in db.scalars(select(Product)).all():
            if p.id > 9:
                bg, icon = _get_badge(p.title)
                svg = f'<svg xmlns="http://w3.org" viewBox="0 0 200 150"><rect width="200" height="150" fill="{bg}"/><text x="100" y="92" font-size="64" text-anchor="middle">{icon}</text></svg>'
                p.image_url = "data:image/svg+xml," + urllib.parse.quote(svg)
                updated += 1
        db.commit()
        print(f"Done! Updated {updated} product images.")
    finally:
        db.close()

if __name__ == "__main__":
    run()

