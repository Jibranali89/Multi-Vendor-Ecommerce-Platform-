"""ShopSphere Store Chatbot Page."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, logged_in, current_role, add_to_cart, esc, NO_SERVER

def _send_prompt(prompt_text: str):
    st.session_state.chat_history.append({"role": "user", "content": prompt_text, "products": []})
    try:
        resp = api.ask_chatbot(prompt_text)
        if resp.ok:
            data = resp.json()
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": data.get("reply", ""),
                "products": data.get("products", []),
            })
        else:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "⚠️ Sorry, server se response nahi mil paya.",
                "products": [],
            })
    except requests.exceptions.RequestException:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": f"⚠️ {NO_SERVER}",
            "products": [],
        })

def show():
    top_l, top_r = st.columns([4, 1], vertical_alignment="center")
    with top_l:
        st.markdown("## 🤖 ShopSphere Assistant")
        st.caption("Products search karein, budget deals poochein, ya apne orders aur policies ki jaankari lein.")
    with top_r:
        if st.button("← Back to Shop", width="stretch"):
            go("home")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": "👋 Namaste! Main **ShopSphere Assistant** hoon. Aap mujhse products, deals, order status, ya return policy ke baare mein pooch sakte hain.",
                "products": [],
            }
        ]

    # Quick Suggestion Chips (Generic & Dynamic)
    q1, q2, q3, q4, q5 = st.columns(5)
    if q1.button("🔥 Best Deals", width="stretch"):
        _send_prompt("Show best deals")
        st.rerun()
    if q2.button("🏪 Categories", width="stretch"):
        _send_prompt("Show categories")
        st.rerun()
    if q3.button("📦 Track My Order", width="stretch"):
        _send_prompt("Track my order")
        st.rerun()
    if q4.button("🔄 Return Policy", width="stretch"):
        _send_prompt("What is your return policy?")
        st.rerun()
    if q5.button("🗑 Clear Chat", width="stretch"):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    # Render Chat Messages
    is_buyer_or_guest = current_role() not in ("vendor", "admin")
    for idx, msg in enumerate(st.session_state.chat_history):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            prods = msg.get("products") or []
            if prods:
                for start in range(0, len(prods), 3):
                    row_prods = prods[start:start + 3]
                    cols = st.columns(3)
                    for c_idx, p in enumerate(row_prods):
                        with cols[c_idx]:
                            with st.container(border=True):
                                st.markdown(f"**{esc(p['title'].title())}**")
                                st.caption(f"Brand: {esc(p.get('brand', ''))}")
                                st.markdown(f"**₹{float(p['price']):,.0f}**")
                                if is_buyer_or_guest:
                                    if st.button(
                                        "🛒 Add to Cart",
                                        key=f"chat_add_{idx}_{p['id']}",
                                        disabled=p["stock"] == 0,
                                        width="stretch",
                                    ):
                                        if not logged_in():
                                            st.session_state.notice = "Please login to add items to your cart."
                                            go("auth")
                                        add_to_cart(p)
                                        st.toast(f"✅ Added '{p['title']}' to cart!")
                                        st.rerun()

    # Chat Input Box
    user_input = st.chat_input("Type your message here... (e.g. 'Smartphone under 20000')")
    if user_input:
        _send_prompt(user_input)
        st.rerun()
