"""Non-destructive bulk seeder: adds 25 categories/sub-categories (total 50) & 40 products."""
from sqlalchemy import select
from app.core.database import SessionLocal
from app.models.category import Category
from app.models.vendor import Vendor
from app.models.product import Product

NEW_MAIN_CATEGORIES = [
    ("Appliances", "appliances"),
    ("Automotive", "automotive"),
    ("Furniture", "furniture"),
    ("Toys & Baby", "toys-baby"),
]

NEW_SUB_CATEGORIES = [
    ("electronics", "Tablets & iPads", "electronics-tablets"),
    ("electronics", "Cameras & Accessories", "electronics-cameras"),
    ("electronics", "Computer Peripherals", "electronics-peripherals"),
    ("electronics", "Smart Home Devices", "electronics-smart-home"),
    ("fashion", "Ethnic Wear", "fashion-ethnic-wear"),
    ("fashion", "Sunglasses & Eyewear", "fashion-eyewear"),
    ("fashion", "Backpacks & Luggage", "fashion-luggage"),
    ("home", "Bedding & Mattresses", "home-bedding"),
    ("home", "Storage & Organizers", "home-storage"),
    ("books", "Academic & Exam Prep", "books-academic"),
    ("books", "Business & Self-Help", "books-business"),
    ("beauty", "Skincare", "beauty-skincare"),
    ("beauty", "Haircare", "beauty-haircare"),
    ("beauty", "Fragrances & Perfumes", "beauty-fragrances"),
    ("sports", "Yoga & Meditation", "sports-yoga"),
    ("sports", "Cycling Gear", "sports-cycling"),
    ("grocery-gourmet", "Organic Spices & Masala", "grocery-spices"),
    ("grocery-gourmet", "Tea & Coffee", "grocery-tea-coffee"),
    ("appliances", "Kitchen Appliances", "appliances-kitchen"),
    ("appliances", "Air Purifiers & Fans", "appliances-air"),
    ("furniture", "Office Chairs & Desks", "furniture-office"),
]

BULK_PRODUCTS = [
    ("electronics-mobiles", "Redmi Note 13 5G 256GB", "Xiaomi", 16999, 14, "120Hz AMOLED display, 108MP camera, 33W fast charger"),
    ("electronics-mobiles", "OnePlus Nord CE 4 Lite 5G", "OnePlus", 19999, 11, "5500mAh battery, 80W fast charging, Sony camera"),
    ("electronics-tablets", "Galaxy Tab A9 Plus 11-Inch", "Samsung", 18499, 8, "11-inch display, quad speakers with Dolby Atmos, 8GB RAM"),
    ("electronics-laptops", "ASUS Vivobook 15 Core i5", "ASUS", 48990, 7, "16GB RAM, 512GB NVMe SSD, FHD anti-glare display"),
    ("electronics-laptops", "Lenovo IdeaPad Slim 3 Ryzen 5", "Lenovo", 43500, 9, "AMD Ryzen 5, 16GB RAM, 512GB SSD, lightweight body"),
    ("electronics-peripherals", "Logitech MX Master 3S Mouse", "Logitech", 8995, 20, "8K DPI sensor, quiet clicks, USB-C rechargeable"),
    ("electronics-peripherals", "Mechanical RGB Gaming Keyboard", "Redragon", 2799, 16, "Tactile switches, anti-ghosting keys, USB-C cable"),
    ("electronics-smartwatches", "Noise ColorFit Pro 5 Smartwatch", "Noise", 3499, 22, "1.85-inch AMOLED display, Bluetooth calling, 100 sports modes"),
    ("electronics-smartwatches", "boAt Wave Call 2 Smart Watch", "boAt", 1499, 30, "1.83-inch HD display, AI voice assistant, IP67 water resistant"),
    ("electronics-headphones-audio", "JBL Tune 760NC Wireless Headphones", "JBL", 4999, 13, "Active Noise Cancellation, JBL Pure Bass, 50-hour battery"),
    ("electronics-cameras", "Canon EOS R100 Mirrorless Camera", "Canon", 46999, 4, "24.1MP APS-C sensor, 4K video recording, 18-45mm lens"),
    ("electronics-smart-home", "Echo Dot 5th Gen Smart Speaker", "Amazon", 4499, 19, "Alexa voice control, deeper bass, temperature sensor"),
    ("fashion-footwear", "Nike Revolution 6 Running Shoes", "Nike", 3695, 12, "Soft foam midsole, breathable mesh upper for running"),
    ("fashion-men-s-clothing", "Levis Slim Fit Indigo Jeans", "Levis", 2299, 18, "Stretchable cotton denim with classic 5-pocket styling"),
    ("fashion-women-s-wear", "Floral Printed Cotton Kurti Set", "Biba", 1599, 20, "Soft breathable pure cotton kurta with palazzo pants"),
    ("fashion-ethnic-wear", "Mens Silk Blend Festive Kurta", "Manyavar", 2499, 10, "Mandarin collar embroidered kurta for weddings and festivals"),
    ("fashion-eyewear", "Polarized Aviator UV400 Sunglasses", "Ray-Ban", 4290, 9, "Lightweight metal frame with UV protection polarized lenses"),
    ("fashion-luggage", "Wildcraft 35L Laptop Backpack", "Wildcraft", 1399, 25, "Padded 15.6-inch laptop compartment, water-resistant"),
    ("fashion-watches-bags", "Fossil Grant Chronograph Watch", "Fossil", 7495, 6, "Roman numeral dial with genuine brown leather strap"),
    ("home-kitchen-dining", "Prestige Non-Stick Cookware Set", "Prestige", 2199, 15, "3-piece granite finish fry pan, kadhai and tawa with lid"),
    ("home-home-decor", "Handcrafted Ceramic Vase Set", "Chumbak", 899, 17, "Matte pastel finish decorative flower vases for living room"),
    ("home-lighting", "Philips Smart Wi-Fi LED Bulb 9W", "Philips", 649, 40, "16 million colors, works with Alexa and Google Assistant"),
    ("home-bedding", "Cotton King Size Bedsheet Set", "Bombay Dyeing", 1199, 24, "300 TC soft breathable floral cotton bedsheet with 2 pillow covers"),
    ("home-storage", "Airtight Kitchen Container Set 12 Pcs", "Cello", 799, 28, "BPA-free food grade transparent jars for pulses and snacks"),
    ("furniture-office", "Ergonomic Mesh Office Chair", "Green Soul", 6999, 7, "Adjustable lumbar support, breathable mesh back, hydraulic height"),
    ("appliances-kitchen", "Philips Digital Air Fryer 4.1L", "Philips", 7999, 9, "Rapid Air technology, 7 presets, uses up to 90 percent less fat"),
    ("appliances-air", "Honeywell HEPA Air Purifier", "Honeywell", 8499, 6, "3-stage filtration removes 99.99 percent PM2.5 pollutants"),
    ("beauty-skincare", "Minimalist 10% Niacinamide Serum", "Minimalist", 599, 35, "Reduces blemishes, controls excess oil, fragrance-free formula"),
    ("beauty-haircare", "Moroccan Argan Oil Hair Serum", "LOreal", 499, 26, "Frizz control and instant shine for dry and damaged hair"),
    ("beauty-fragrances", "Engage Yang Eau De Parfum 100ml", "Engage", 549, 21, "Long-lasting fruity floral fragrance for everyday wear"),
    ("books-business", "Atomic Habits by James Clear", "Penguin", 449, 50, "Bestselling guide to building good habits and breaking bad ones"),
    ("books-academic", "Data Structures and Algorithms in Python", "OReilly", 799, 18, "Complete guide with coding examples for interviews and exams"),
    ("sports-gym-fitness", "Adjustable Dumbbell Set 20kg", "Kore", 1899, 14, "PVC-coated weight plates with chrome rods for home workout"),
    ("sports-yoga", "6mm Anti-Slip TPE Yoga Mat", "Boldfit", 699, 32, "Eco-friendly high-density cushioning for yoga and exercise"),
    ("sports-cricket-outdoor", "Kashmir Willow Full-Size Cricket Bat", "SG", 1499, 12, "Thick edges, Singapore cane handle with grip"),
    ("sports-cycling", "ISI Certified Matte Cycling Helmet", "Strauss", 899, 16, "Lightweight breathable vents with adjustable dial fit"),
    ("grocery-dry-fruits-nuts", "California Roasted Almonds 500g", "Happilo", 549, 25, "Crunchy premium almonds rich in protein and dietary fiber"),
    ("grocery-spices", "Organic Saffron and Garam Masala Combo", "Organic India", 399, 30, "100 percent pure farm-sourced aromatic Indian spices"),
    ("grocery-tea-coffee", "Assam Loose Leaf Green Tea 250g", "Vahdam", 449, 22, "Antioxidant-rich whole leaf Himalayan green tea"),
    ("grocery-gourmet-snacks-beverages", "Dark Chocolate Oat Cookies 400g", "Open Secret", 299, 35, "Zero maida healthy snack made with rolled oats and dark cocoa"),
]

def run():
    db = SessionLocal()
    try:
        vendor = db.scalar(select(Vendor).order_by(Vendor.id.asc()))
        if not vendor:
            print("No approved vendor found in database.")
            return

        cats_by_slug = {c.slug: c for c in db.scalars(select(Category)).all()}
        for name, slug in NEW_MAIN_CATEGORIES:
            if slug not in cats_by_slug:
                c = Category(name=name, slug=slug, parent_id=None)
                db.add(c)
                db.flush()
                cats_by_slug[slug] = c

        for parent_slug, sub_name, sub_slug in NEW_SUB_CATEGORIES:
            parent = cats_by_slug.get(parent_slug)
            if parent and sub_slug not in cats_by_slug:
                c = Category(name=sub_name, slug=sub_slug, parent_id=parent.id)
                db.add(c)
                db.flush()
                cats_by_slug[sub_slug] = c

        existing_titles = {t.lower() for t in db.scalars(select(Product.title)).all()}
        added_prods = 0
        for cat_slug, title, brand, price, stock, desc in BULK_PRODUCTS:
            if title.lower() in existing_titles:
                continue
            cat = cats_by_slug.get(cat_slug)
            if not cat:
                continue
            db.add(
                Product(
                    vendor_id=vendor.id,
                    category_id=cat.id,
                    title=title,
                    brand=brand,
                    description=desc,
                    price=price,
                    stock=stock,
                    image_url=None,
                    is_active=True,
                )
            )
            existing_titles.add(title.lower())
            added_prods += 1

        db.commit()
        total_cats = len(db.scalars(select(Category)).all())
        total_prods = len(db.scalars(select(Product)).all())
        print(f"Done! Total Categories: {total_cats} | New Products Added: {added_prods} | Total Products: {total_prods}")
    finally:
        db.close()

if __name__ == "__main__":
    run()

