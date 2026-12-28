"""ShopSphere frontend - router + role-based navbar."""
import requests
import streamlit as st
from utils import api_client as api
from utils.styles import inject_css, BRAND
from views import home, auth, account, vendor, admin, verify, cart, chat
from views.common import go, logged_in, current_role, logout, cart_count, detail, NO_SERVER

st.set_page_config(page_title=BRAND, page_icon="🛍️", layout="wide")
inject_css()

if "page" not in st.session_state:
    st.session_state.page = "home"

def handle_verify_link():
    token = st.query_params.get("verify")
    if not token:
        return
    try:
        r = api.verify_email(token)
        message = r.json().get("detail", "Email verified.") if r.ok else detail(r, "Verification failed")
        st.session_state.verify_result = (r.ok, message)
    except requests.exceptions.RequestException:
        st.session_state.verify_result = (False, NO_SERVER)
    st.query_params.clear()
    st.session_state.page = "verify"

def _search_changed():
    st.session_state.page = "home"

def navbar():
    if logged_in():
        role = current_role()
        if role in ("vendor", "admin"):
            c_brand, c_search, c1, c2, c3, c4 = st.columns(
                [2.0, 3.4, 1.3, 1.1, 1.2, 1.1], vertical_alignment="center"
            )
            c_brand.markdown('<div class="brand">🛍️ ' + BRAND + '</div>', unsafe_allow_html=True)
            c_search.text_input(
                "search", placeholder="Search for products, brands and more", key="search_q",
                label_visibility="collapsed", on_change=_search_changed
            )
            if role == "vendor" and c1.button("📊 Dashboard", key="nav_vendor", width="stretch"):
                go("vendor")
            if role == "admin" and c1.button("🛠 Admin", key="nav_admin", width="stretch"):
                go("admin")
            if c2.button("💬 Help", key="nav_chat", width="stretch"):
                go("chat")
            if c3.button("👤 Account", key="nav_account", width="stretch"):
                go("account")
            if c4.button("Logout", key="nav_logout", width="stretch"):
                logout()
        else:
            cnt = cart_count()
            cart_label = f"🛒 Cart ({cnt})" if cnt > 0 else "🛒 Cart"
            c_brand, c_search, c1, c2, c3, c4 = st.columns(
                [1.9, 3.5, 1.2, 1.1, 1.2, 1.1], vertical_alignment="center"
            )
            c_brand.markdown('<div class="brand">🛍️ ' + BRAND + '</div>', unsafe_allow_html=True)
            c_search.text_input(
                "search", placeholder="Search for products, brands and more", key="search_q",
                label_visibility="collapsed", on_change=_search_changed
            )
            if c1.button(cart_label, key="nav_cart", width="stretch"):
                go("cart")
            if c2.button("💬 Help", key="nav_chat", width="stretch"):
                go("chat")
            if c3.button("👤 Account", key="nav_account", width="stretch"):
                go("account")
            if c4.button("Logout", key="nav_logout", width="stretch"):
                logout()
    else:
        c_brand, c_search, c1, c2 = st.columns(
            [2.0, 4.8, 1.2, 1.3], vertical_alignment="center"
        )
        c_brand.markdown('<div class="brand">🛍️ ' + BRAND + '</div>', unsafe_allow_html=True)
        c_search.text_input(
            "search", placeholder="Search for products, brands and more", key="search_q",
            label_visibility="collapsed", on_change=_search_changed
        )
        if c1.button("💬 Help", key="nav_chat", width="stretch"):
            go("chat")
        if c2.button("🔑 Login", key="nav_login", width="stretch"):
            go("auth")

handle_verify_link()
navbar()
page = st.session_state.page
if page == "auth" and logged_in():
    page = "home"
{"home": home.show, "auth": auth.show, "account": account.show,
 "vendor": vendor.show, "admin": admin.show, "verify": verify.show,
 "cart": cart.show, "chat": chat.show}.get(page, home.show)()
