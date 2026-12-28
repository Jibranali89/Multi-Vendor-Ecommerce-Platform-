"""Small helpers shared by every page."""
import html
import streamlit as st

NO_SERVER = "Cannot reach the server. Is the backend running on port 8000?"
ICONS = {"electronics": "🎧", "fashion": "👕", "home": "🏠",
         "books": "📚", "beauty": "💄", "sports": "⚽",
         "grocery": "🛒", "appliances": "📺", "automotive": "🏍️", "furniture": "🛋️"}

def esc(value):
    """Escape text before putting it inside HTML (vendor text is untrusted)."""
    return html.escape(str(value), quote=True)

def category_icon(name):
    key = name.split("›")[0].strip().lower()
    return ICONS.get(key, "📦")

def go(page):
    st.session_state.page = page
    st.rerun()

def logged_in():
    return "token" in st.session_state

def current_role():
    return st.session_state.get("role")

def logout():
    for k in ("token", "role", "cart"):
        st.session_state.pop(k, None)
    go("home")

# ---- Cart Helpers ----
def get_cart() -> dict:
    """Returns dict: {product_id: {'product': dict, 'qty': int}}"""
    if "cart" not in st.session_state:
        st.session_state.cart = {}
    return st.session_state.cart

def cart_count() -> int:
    return sum(item["qty"] for item in get_cart().values())

def add_to_cart(product: dict):
    cart = get_cart()
    pid = product["id"]
    if pid in cart:
        if cart[pid]["qty"] < product["stock"]:
            cart[pid]["qty"] += 1
            cart[pid]["product"] = product
    else:
        cart[pid] = {"product": product, "qty": 1}

def clear_cart():
    st.session_state.cart = {}

def detail(resp, default):
    """Turn an API error response into a readable message."""
    try:
        d = resp.json().get("detail", default)
    except ValueError:
        return default
    if isinstance(d, str):
        return d
    if isinstance(d, list) and d:
        return "; ".join(str(x.get("msg", "")).replace("Value error, ", "") for x in d)
    return default

def flash(kind, message):
    """Show a message after the next rerun (e.g. after saving a form)."""
    st.session_state.flash = (kind, message)

def show_flash():
    item = st.session_state.pop("flash", None)
    if item:
        getattr(st, item[0])(item[1])
