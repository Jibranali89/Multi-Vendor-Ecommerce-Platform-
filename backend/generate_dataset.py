"""Generates ShopSphere fine-tuning dataset (shopsphere_train.jsonl) from live MySQL catalog."""
import json
import random
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from app.core.database import SessionLocal
from app.models.product import Product

SYSTEM_PROMPT = (
    "You are ShopSphere AI Assistant, a concise and accurate Indian e-commerce shopping helper. "
    "Always reply in clear, polite English (2-3 short sentences max) using ONLY the exact prices in Rs. "
    "and stock counts from LIVE STORE DATA. Never invent products or give generic filler."
)

STATIC_QA = [
    ("Hi", "Hello! Welcome to ShopSphere. How can I help you with products, deals, or order tracking today?"),
    ("Namaste", "Namaste! Welcome to ShopSphere. Ask me about any product, budget deals, or your order status."),
    ("What is your return policy?", "ShopSphere offers a 7-day easy return and exchange policy on unused items. Refunds are processed within 3-5 working days to your original payment method."),
    ("Return policy kya hai?", "You can return or exchange any unused item within 7 days of delivery. Refunds are credited within 3-5 working days."),
    ("How long does delivery take?", "Standard delivery takes 2-4 working days across India, and shipping is completely free on orders above Rs.499."),
    ("Delivery kitne din mein hoti hai?", "Standard delivery takes 2-4 working days, and orders above Rs.499 qualify for free delivery."),
    ("What payment methods do you accept?", "We accept UPI, Credit/Debit Cards, Net Banking, and Cash on Delivery (COD)."),
    ("COD available hai kya?", "Yes, Cash on Delivery (COD) is available along with UPI, Cards, and Net Banking."),
    ("Track my order", "You can view your live order status in Account -> My Orders, or share your query after logging in so I can fetch your recent orders."),
    ("Mera order status kya hai?", "Please make sure you are logged in, or check Account -> My Orders to view the real-time status of your orders."),
]

def run():
    db = SessionLocal()
    try:
        products = db.scalars(
            select(Product).options(joinedload(Product.vendor), joinedload(Product.category)).where(Product.is_active == True)  # noqa: E712
        ).unique().all()

        records = []

        # 1. Policy & Greeting examples
        for q, a in STATIC_QA:
            records.append({
                "instruction": SYSTEM_PROMPT,
                "input": f"LIVE STORE DATA:\nWebsite: ShopSphere\n\nCustomer: {q}",
                "output": a,
            })

        # 2. Product-specific English & Hinglish Q&A from real MySQL rows
        for p in products:
            cat = p.category.name if p.category else "General"
            brand = p.brand or (p.vendor.store_name if p.vendor else "ShopSphere")
            price = int(float(p.price))
            stock_msg = f"{p.stock} units in stock" if p.stock > 0 else "currently out of stock"

            context = (
                f"LIVE STORE DATA:\n"
                f"- {p.title} | Category: {cat} | Brand: {brand} | Price: Rs.{price:,} | Stock: {p.stock}"
            )

            prompts_and_answers = [
                (
                    f"{p.title} kitne ka hai aur stock mein hai kya?",
                    f"Yes! {p.title} by {brand} is available for Rs.{price:,} under {cat}, with {stock_msg}."
                ),
                (
                    f"Tell me the price and availability of {p.title}",
                    f"{p.title} ({brand}) is priced at Rs.{price:,} and is {stock_msg}."
                ),
                (
                    f"kya {p.title.split()[0]} available hai {cat.lower()} ke",
                    f"Yes, we have {p.title} from {brand} in our {cat} category for Rs.{price:,} ({stock_msg})."
                ),
                (
                    f"Suggest a good product in {cat} under Rs.{price + 500:,}",
                    f"I recommend the {p.title} by {brand} priced at Rs.{price:,}. It has {stock_msg} and is ready to order."
                ),
            ]

            for q, a in prompts_and_answers:
                records.append({
                    "instruction": SYSTEM_PROMPT,
                    "input": f"{context}\n\nCustomer: {q}",
                    "output": a,
                })

        random.shuffle(records)
        out_path = "shopsphere_train.jsonl"
        with open(out_path, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

        print(f"Done! Generated {len(records)} training examples in backend/{out_path}")
    finally:
        db.close()

if __name__ == "__main__":
    run()

