"""AI Shopping Assistant router powered by Fine-Tuned Ollama (LLaMA) + Live MySQL Context + Safe Fallback."""
import json
import os
import re
import urllib.request
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, Header
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.security import decode_token
from app.models.product import Product
from app.models.category import Category
from app.models.vendor import VendorStatus
from app.models.order import Order

router = APIRouter(prefix="/chat", tags=["Chatbot"])

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
OLLAMA_PORT = os.getenv("OLLAMA_PORT", "11434")
OLLAMA_URL = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/generate"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "shopsphere")


class ChatIn(BaseModel):
    message: str


class ChatOut(BaseModel):
    reply: str
    products: list[dict] = []


WORD_SYNONYMS = {
    "phn": "phone",
    "phns": "phone",
    "mob": "mobile",
    "lappy": "laptop",
    "headphn": "headphone",
    "earphn": "earphone",
    "thousnad": "thousand",
    "thousnd": "thousand",
}

PHRASE_FIXES = [
    (r"\bsmart\s+phones?\b", "smartphone"),
    (r"\bhead\s+phones?\b", "headphone"),
    (r"\bear\s+phones?\b", "earphone"),
    (r"\bt\s+shirts?\b", "tshirt"),
    (r"\bles+\s*(?:th[ae]n)?\b", "less"),
]

EXPAND_TERMS = {
    "phone": ["smartphone", "mobile"],
    "smartphone": ["smartphone", "mobile"],
    "mobile": ["mobile", "smartphone"],
    "laptop": ["laptop", "ultrabook", "notebook", "macbook"],
    "headphone": ["headphone", "earphone", "earbud", "headset"],
    "shirt": ["shirt", "tshirt", "polo"],
    "shoe": ["shoe", "sneaker", "footwear", "slipper"],
}


def _normalize_text(text: str) -> str:
    low = text.lower().strip()
    for pat, rep in PHRASE_FIXES:
        low = re.sub(pat, rep, low)
    words = [WORD_SYNONYMS.get(w, w) for w in re.findall(r"[a-z0-9]+", low)]
    return " ".join(words)


def _extract_max_price(norm_text: str) -> Optional[float]:
    norm_text = re.sub(r"\b(\d+)\s*k\b", lambda m: str(int(m.group(1)) * 1000), norm_text)

    def _thou_repl(m):
        val = int(m.group(1))
        return str(val * 1000 if val < 1000 else val)

    norm_text = re.sub(r"\b(\d+)\s*thousand\b", _thou_repl, norm_text)
    match = re.search(r"(?:under|below|less|upto|up to|budget|rs|within)\s+(\d+)", norm_text)
    if match:
        return float(match.group(1))
    return None


def _optional_user_id(authorization: Optional[str]) -> Optional[int]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        payload = decode_token(authorization.split(" ", 1)[1].strip())
        return int(payload["sub"])
    except Exception:
        return None


def _search_products(norm: str, db: Session) -> tuple[list[Product], Optional[float]]:
    max_price = _extract_max_price(norm)
    stop_words = {
        "show", "me", "find", "search", "for", "best", "top", "cheap", "buy",
        "want", "under", "below", "less", "than", "then", "upto", "up", "to", "budget",
        "products", "product", "items", "item", "in", "of", "the", "a", "an", "is", "are",
        "and", "or", "with", "from", "that", "this", "any", "some", "have", "has",
        "rs", "rupees", "price", "cost", "rate", "stock", "available", "availability",
        "deals", "deal", "all", "within", "offer", "thousand", "k", "suggest",
        "recommend", "good", "please", "can", "you", "give", "tell", "about", "what",
        "dikhao", "chahiye", "chayie", "hai", "hain", "kya", "mein", "ka", "ki",
        "ke", "ko", "se", "aur", "kitne", "kitna", "mje", "mujhe", "ek", "badiya",
        "kro", "karo", "batao", "btao", "mil", "jayega", "hoga", "ya"
    }
    words = [w for w in norm.split() if len(w) >= 3 and w not in stop_words and not w.isdigit()]

    stmt = (
        select(Product)
        .join(Category, Product.category_id == Category.id)
        .options(joinedload(Product.vendor), joinedload(Product.category))
        .where(Product.is_active == True)  # noqa: E712
    )

    if any(w in norm for w in ("deal", "offer", "cheap", "budget")):
        stmt = stmt.where(Product.stock > 0).order_by(Product.price.asc())

    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)

    if words:
        sub_clauses = []
        for w in words:
            stem = w[:-1] if (w.endswith("s") and len(w) > 3) else w
            variants = EXPAND_TERMS.get(stem, [stem])
            for v in variants:
                like_pat = f"%{v}%"
                sub_clauses.extend([
                    Product.title.ilike(like_pat),
                    Product.brand.ilike(like_pat),
                    Category.name.ilike(like_pat),
                ])
        stmt = stmt.where(or_(*sub_clauses))

    if any(w in words for w in ("phone", "smartphone", "mobile")) and not any(
        w in words for w in ("headphone", "earphone", "earbud", "headset")
    ):
        stmt = stmt.where(~Product.title.ilike("%headphone%"), ~Product.title.ilike("%earphone%"))

    products = db.scalars(stmt.limit(20)).unique().all()
    approved = [p for p in products if p.vendor and p.vendor.status == VendorStatus.approved]

    if words and approved:
        def _score(prod: Product) -> int:
            title_brand = f"{prod.title} {prod.brand or ''}".lower()
            return sum(
                1 for w in words
                if (w[:-1] if w.endswith("s") and len(w) > 3 else w) in title_brand
            )

        scored = sorted(approved, key=_score, reverse=True)
        top_score = _score(scored[0])
        if top_score > 0:
            approved = [p for p in scored if _score(p) == top_score]

    return approved[:6], max_price


def _ask_ollama(user_msg: str, store_context: str) -> Optional[str]:
    prompt = (
        f"LIVE STORE DATA:\n{store_context}\n\n"
        f"Customer: {user_msg}"
    )
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.1, "repeat_penalty": 1.2, "num_predict": 140},
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            text = body.get("response", "").strip()
            if text:
                return text
    except Exception:
        pass
    return None


@router.post("", response_model=ChatOut)
def ask_chatbot(
    data: ChatIn,
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    msg = data.message.strip()
    if not msg:
        return ChatOut(reply="Please type a message so I can help you!")

    norm = _normalize_text(msg)
    user_id = _optional_user_id(authorization)

    cats = db.scalars(select(Category).where(Category.parent_id.is_(None))).all()
    cat_names = ", ".join(c.name.title() for c in cats) if cats else "Electronics, Fashion, Home"

    order_info = "User is not logged in."
    if user_id:
        recent = db.scalars(
            select(Order).where(Order.buyer_id == user_id).order_by(Order.id.desc()).limit(3)
        ).all()
        if recent:
            order_info = "; ".join(
                f"Order #{o.id}: Rs.{float(o.total_amount):,.0f}, Status={o.status.value.upper()}"
                for o in recent
            )
        else:
            order_info = "User has no orders yet."

    matched_products, max_price = _search_products(norm, db)

    prioritized = list(matched_products)
    if len(prioritized) < 8:
        all_prods = db.scalars(
            select(Product).options(joinedload(Product.vendor), joinedload(Product.category)).where(Product.is_active == True).limit(15)  # noqa: E712
        ).unique().all()
        seen_ids = {p.id for p in prioritized}
        for p in all_prods:
            if p.id not in seen_ids and p.vendor and p.vendor.status == VendorStatus.approved:
                prioritized.append(p)
                seen_ids.add(p.id)
                if len(prioritized) >= 8:
                    break

    prod_lines = "\n".join(
        f"- {p.title} | Category: {p.category.name if p.category else 'General'} | Brand: {p.brand or p.vendor.store_name} | Price: Rs.{float(p.price):,.0f} | Stock: {p.stock}"
        for p in prioritized
    ) or "No products available."

    store_context = (
        f"Website: ShopSphere\n"
        f"Main Categories: {cat_names}\n"
        f"Return Policy: 7-day easy return & refund within 3-5 working days.\n"
        f"Shipping: Free delivery above Rs.499, 2-4 working days.\n"
        f"Payments: UPI, Cards, Net Banking, Cash on Delivery (COD).\n"
        f"Customer Orders: {order_info}\n"
        f"Store Product Catalog:\n{prod_lines}"
    )

    prod_cards = [
        {
            "id": p.id,
            "title": p.title,
            "price": float(p.price),
            "stock": p.stock,
            "brand": p.brand or p.vendor.store_name,
            "image_url": p.image_url,
        }
        for p in matched_products
    ]

    ai_reply = _ask_ollama(msg, store_context)
    if ai_reply:
        return ChatOut(reply=ai_reply, products=prod_cards)

       # ---- Safe Rule-Based Fallback (Windows/Ubuntu zero-crash guard) ----
    if any(w in norm for w in ("my order", "track", "order status", "orders")):
        return ChatOut(reply=f"Order Status: {order_info}")
    if any(w in norm for w in ("return", "refund", "exchange")):
        return ChatOut(reply="Return Policy: 7-day easy return and refund within 3-5 working days.")
    if matched_products:
        lines = ["Matching Products:"] + [
            f"- {p.title.title()} - Rs.{float(p.price):,.0f} (Stock: {p.stock})"
            for p in matched_products
        ]
        return ChatOut(reply="\n".join(lines), products=prod_cards)

    budget_note = f" Rs.{max_price:,.0f} ke andar" if max_price else ""
    return ChatOut(reply=f"Mujhe{budget_note} koi matching product nahi mila. Try: 'Smart phone less 20000' ya 'Best deals'.")

