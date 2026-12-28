"""Public landing page: Flipkart-style Left Filter Sidebar + 3-Column Product Grid + Buyer Cart."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, logged_in, current_role, add_to_cart, esc, category_icon, NO_SERVER

CAT_ICONS = {
    "all": "🏪",
    "electronics": "📱",
    "fashion": "👕",
    "clothing": "👗",
    "beauty": "💄",
    "books": "📚",
    "grocery & gourmet": "🛒",
    "grocery": "🛒",
    "home": "🏠",
    "sports": "⚽",
    "appliances": "📺",
    "automotive": "🏍️",
    "furniture": "🛋️",
}

def _cat_label(name: str) -> str:
    icon = CAT_ICONS.get(name.strip().lower(), "🏷️")
    return f"{icon} {name.title()}"

def card_html(p):
    if p.get("image_url"):
        img = '<img src="' + esc(p["image_url"]) + '">'
    else:
        img = category_icon(p["category_name"])

    if p["stock"] == 0:
        stock = '<div class="stock-out">Out of stock</div>'
    elif p["stock"] <= 5:
        stock = '<div class="stock-low">Hurry, only ' + str(p["stock"]) + ' left!</div>'
    else:
        stock = '<div class="stock-ok">In stock · Free delivery</div>'

    price = float(p["price"])
    disc_pct = 12 + (p["id"] % 5) * 4
    mrp = round(price * 100 / (100 - disc_pct))
    rating = round(4.1 + (p["id"] % 8) * 0.1, 1)
    brand_text = esc(p["brand"]) if p.get("brand") else esc(p["vendor_name"])

    return (
        '<div class="pimg">' + img + '</div>'
        '<div class="fk-brand">' + brand_text + '</div>'
        '<div class="pname" title="' + esc(p["title"]) + '">' + esc(p["title"].title()) + '</div>'
        '<div class="fk-rating-row">'
        '<span class="fk-star">' + str(rating) + ' ★</span>'
        '<span class="fk-assured">✔ Assured</span>'
        '</div>'
        '<div class="fk-price-row">'
        '<span class="pprice">₹' + format(price, ",.0f") + '</span>'
        '<span class="pmrp">₹' + format(mrp, ",.0f") + '</span>'
        '<span class="poff">' + str(disc_pct) + '% off</span>'
        '</div>'
        '<div class="pvendor">Seller: ' + esc(p["vendor_name"]) + ' · ' + esc(p["category_name"]) + '</div>'
        + stock
    )

def show():
    st.markdown(
        '<div class="fk-banner">'
        '<div>'
        '<div class="fk-pill">⚡ Big Saving Days · Multi-Vendor Deals</div>'
        '<h2>Top Brands. Trusted Sellers. Best Prices.</h2>'
        '<p>Shop across Electronics, Fashion, Grocery & more with AI-powered assistance.</p>'
        '</div>'
        '<div style="font-size:3.2rem; opacity:0.95;">🛍️</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    try:
        cats = api.get_categories().json()
        brands_resp = api.get_brands()
        brands = brands_resp.json() if brands_resp.ok else []
    except requests.exceptions.RequestException:
        st.error(NO_SERVER)
        return

    filter_col, grid_col = st.columns([1.15, 3.6], gap="large")

    # ---------------- LEFT SIDEBAR: FLIPKART STYLE FILTERS ----------------
    with filter_col:
        with st.container(border=True):
            st.markdown("### 🎛 Filters")
            if st.button("🔄 Reset All Filters", key="reset_filters", width="stretch"):
                st.session_state["side_main_cat"] = "🏪 All Categories"
                st.session_state["side_brand"] = "All Brands"
                st.session_state["side_max_price"] = 100000
                st.session_state["side_in_stock"] = False
                st.rerun()

            st.divider()
            st.markdown("**CATEGORIES**")
            mains = [c for c in cats if c.get("parent_id") is None]
            main_labels = ["🏪 All Categories"] + [_cat_label(c["name"]) for c in mains]
            label_to_main = {_cat_label(c["name"]): c for c in mains}

            main_choice = st.selectbox(
                "Main Category",
                main_labels,
                label_visibility="collapsed",
                key="side_main_cat",
            )
            selected_main = label_to_main.get(main_choice)
            cat_id = selected_main["id"] if selected_main else None

            if selected_main:
                subs = [c for c in cats if c.get("parent_id") == selected_main["id"]]
                if subs:
                    st.markdown("**SUB-CATEGORIES**")
                    sub_names = [f"All {selected_main['name'].title()}"] + [s["name"].title() for s in subs]
                    sub_choice = st.selectbox(
                        "Sub-Category",
                        sub_names,
                        label_visibility="collapsed",
                        key=f"side_sub_{selected_main['id']}",
                    )
                    selected_sub = next((s for s in subs if s["name"].title() == sub_choice), None)
                    if selected_sub:
                        cat_id = selected_sub["id"]

            st.divider()
            st.markdown("**BRAND**")
            brand_choice = st.selectbox(
                "Brand",
                ["All Brands"] + brands,
                label_visibility="collapsed",
                key="side_brand",
            )

            st.divider()
            st.markdown("**MAX PRICE (₹)**")
            max_price = st.slider(
                "Max Price",
                min_value=100,
                max_value=100000,
                value=100000,
                step=500,
                label_visibility="collapsed",
                key="side_max_price",
            )
            st.caption(f"Up to **₹{max_price:,}**")

            st.divider()
            only_in_stock = st.checkbox("Exclude Out of Stock", value=False, key="side_in_stock")

    # ---------------- RIGHT SIDE: PRODUCT GRID ----------------
    with grid_col:
        selected_brand = None if brand_choice == "All Brands" else brand_choice
        query = st.session_state.get("search_q", "").strip()
        try:
            resp = api.get_products(cat_id, query or None, selected_brand)
            items = resp.json() if resp.ok else []
        except requests.exceptions.RequestException:
            st.error(NO_SERVER)
            return

        items = [p for p in items if float(p["price"]) <= max_price]
        if only_in_stock:
            items = [p for p in items if p["stock"] > 0]

        active_tags = []
        if selected_main:
            active_tags.append(selected_main["name"].title())
        if selected_brand:
            active_tags.append(f"Brand: {selected_brand}")
        if max_price < 100000:
            active_tags.append(f"Under ₹{max_price:,}")
        if query:
            active_tags.append(f"Search: “{query}”")

        header_text = f"**Showing {len(items)} products**"
        if active_tags:
            header_text += " · " + " | ".join(active_tags)
        st.markdown(header_text)

        if not items:
            st.markdown(
                '<div class="empty"><h3>No products match these filters</h3>'
                '<p>Click "Reset All Filters" on the left to see all items.</p></div>',
                unsafe_allow_html=True,
            )
            return

        is_buyer_or_guest = current_role() not in ("vendor", "admin")
        for start in range(0, len(items), 3):
            cols = st.columns(3)
            for col, p in zip(cols, items[start:start + 3]):
                with col:
                    with st.container(border=True):
                        st.markdown(card_html(p), unsafe_allow_html=True)
                        if is_buyer_or_guest:
                            if st.button(
                                "🛒 Add to Cart",
                                key="add_" + str(p["id"]),
                                disabled=p["stock"] == 0,
                                width="stretch",
                            ):
                                if not logged_in():
                                    st.session_state.notice = "Please login to add items to your cart."
                                    go("auth")
                                add_to_cart(p)
                                st.toast(f"✅ Added '{p['title']}' to your cart!")
                                st.rerun()
