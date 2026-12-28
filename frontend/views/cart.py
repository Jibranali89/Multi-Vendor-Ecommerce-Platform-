"""Flipkart-style Shopping Cart & Razorpay-style Secure Checkout Gateway."""
import random
import time
import requests
import streamlit as st
from utils import api_client as api
from views.common import (go, logged_in, current_role, get_cart, clear_cart, esc,
                          category_icon, detail, flash, NO_SERVER)

QR_SVG = """
<svg width="115" height="115" viewBox="0 0 100 100" xmlns="http://w3.org" style="background:white; padding:6px; border-radius:6px; border:1px solid #E2E8F0;">
  <rect x="8" y="8" width="26" height="26" fill="none" stroke="#1E293B" stroke-width="5"/>
  <rect x="15" y="15" width="12" height="12" fill="#1E293B"/>
  <rect x="66" y="8" width="26" height="26" fill="none" stroke="#1E293B" stroke-width="5"/>
  <rect x="73" y="15" width="12" height="12" fill="#1E293B"/>
  <rect x="8" y="66" width="26" height="26" fill="none" stroke="#1E293B" stroke-width="5"/>
  <rect x="15" y="73" width="12" height="12" fill="#1E293B"/>
  <rect x="42" y="10" width="6" height="14" fill="#1E293B"/>
  <rect x="52" y="18" width="6" height="16" fill="#1E293B"/>
  <rect x="10" y="42" width="16" height="6" fill="#1E293B"/>
  <rect x="32" y="42" width="14" height="14" fill="#2874F0"/>
  <rect x="52" y="42" width="10" height="6" fill="#1E293B"/>
  <rect x="70" y="42" width="20" height="6" fill="#1E293B"/>
  <rect x="42" y="62" width="8" height="28" fill="#1E293B"/>
  <rect x="56" y="56" width="14" height="14" fill="#1E293B"/>
  <rect x="76" y="66" width="14" height="8" fill="#1E293B"/>
  <rect x="58" y="78" width="32" height="12" fill="#1E293B"/>
</svg>
"""

def _complete_order(cart, address: str, short_mode: str, simulate_gateway: bool = False):
    if simulate_gateway:
        txn_id = f"SHP{random.randint(10000000, 99999999)}"
        with st.status("🔒 Connecting to ShopSphere Secure Payment Gateway...", expanded=True) as status:
            st.write("Verifying payment details & merchant account...")
            time.sleep(0.7)
            st.write("Authorizing transaction with bank...")
            time.sleep(0.7)
            st.write(f"✅ Payment Authorized! Transaction ID: `pay_{txn_id}`")
            status.update(label="Payment Verified Successfully!", state="complete", expanded=False)
        final_payment = f"{short_mode} · TXN:{txn_id}"[:40]
    else:
        final_payment = short_mode[:40]

    payload_items = [{"product_id": pid, "quantity": entry["qty"]} for pid, entry in cart.items()]
    try:
        resp = api.place_order(payload_items, address.strip(), final_payment)
        if resp.status_code == 201:
            created_orders = resp.json()
            clear_cart()
            st.session_state.pop("checkout_step", None)
            flash(
                "success",
                f"🎉 Order Confirmed! ({len(created_orders)} shipment(s) created · {final_payment})",
            )
            go("account")
        else:
            st.error(detail(resp, "Could not place order"))
    except requests.exceptions.RequestException:
        st.error(NO_SERVER)

def show():
    if not logged_in():
        st.session_state.notice = "Please login to view your shopping cart."
        go("auth")
    if current_role() in ("vendor", "admin"):
        go("home")

    if st.button("← Continue Shopping", key="back_from_cart", width="stretch"):
        st.session_state.pop("checkout_step", None)
        go("home")

    cart = get_cart()
    if not cart:
        st.markdown(
            '<div class="empty">'
            '<div style="font-size:3.5rem;">🛒</div>'
            '<h3>Your ShopSphere Cart is empty!</h3>'
            '<p>Explore our top deals across Electronics, Fashion & Grocery.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    st.markdown("## 🛒 My Shopping Cart")
    left_col, right_col = st.columns([2.05, 1.3], gap="large")

    with left_col:
        for pid in list(cart.keys()):
            entry = cart[pid]
            p = entry["product"]
            qty = entry["qty"]
            with st.container(border=True):
                c_img, c_info, c_qty, c_del = st.columns([0.9, 2.5, 1.3, 0.6], vertical_alignment="center")
                with c_img:
                    if p.get("image_url"):
                        st.markdown(
                            f'<img src="{esc(p["image_url"])}" style="width:72px; height:72px; object-fit:contain; border-radius:6px;">',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown(
                            f'<div style="font-size:2.4rem; text-align:center;">{category_icon(p["category_name"])}</div>',
                            unsafe_allow_html=True,
                        )

                with c_info:
                    st.markdown(f"**{esc(p['title'].title())}**")
                    st.caption(f"Seller: {esc(p['vendor_name'])} · ₹{float(p['price']):,.0f} each")

                with c_qty:
                    b_minus, b_val, b_plus = st.columns([1, 1, 1], vertical_alignment="center")
                    if b_minus.button("−", key=f"dec_{pid}"):
                        if qty > 1:
                            cart[pid]["qty"] -= 1
                        else:
                            del cart[pid]
                        st.rerun()
                    b_val.markdown(f"<div style='text-align:center; font-weight:700;'>{qty}</div>", unsafe_allow_html=True)
                    if b_plus.button("+", key=f"inc_{pid}", disabled=qty >= p["stock"]):
                        cart[pid]["qty"] += 1
                        st.rerun()

                with c_del:
                    if st.button("🗑", key=f"rem_{pid}"):
                        del cart[pid]
                        st.rerun()

    with right_col:
        total_items = sum(item["qty"] for item in cart.values())
        total_price = sum(float(item["product"]["price"]) * item["qty"] for item in cart.values())
        sellers = {item["product"]["vendor_name"] for item in cart.values()}

        with st.container(border=True):
            st.markdown("#### PRICE DETAILS")
            st.divider()
            st.markdown(f"**Price ({total_items} item{'s' if total_items > 1 else ''}):** ₹{total_price:,.0f}")
            st.markdown("**Delivery Charges:** <span style='color:#388E3C; font-weight:700;'>FREE</span>", unsafe_allow_html=True)
            if len(sellers) > 1:
                st.caption(f"📦 Multi-vendor order: splits into {len(sellers)} seller shipments.")
            st.divider()
            st.markdown(f"### Total Payable: ₹{total_price:,.0f}")

            address = st.text_area(
                "1. Delivery Address",
                placeholder="House/Flat No., Street, Area, City, Pincode",
                height=75,
                key="ship_addr",
            )

            if not st.session_state.get("checkout_step"):
                if st.button("PROCEED TO PAYMENT →", key="goto_pay_btn", width="stretch"):
                    if len(address.strip()) < 8:
                        st.warning("Please enter a complete delivery address (at least 8 characters).")
                    else:
                        st.session_state["checkout_step"] = "pay"
                        st.rerun()
            else:
                st.markdown(
                    '<div style="background:#1E293B; color:white; padding:10px 14px; border-radius:8px; margin:8px 0;">'
                    '<div style="font-size:0.85rem; font-weight:700;">🔒 ShopSphere Secure Pay</div>'
                    '<div style="font-size:0.72rem; color:#94A3B8;">256-bit SSL Encrypted · Instant Verification</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                t_upi, t_card, t_cod = st.tabs(["📱 UPI / QR", "💳 Card", "💵 COD"])

                with t_upi:
                    st.markdown(
                        f"<div style='text-align:center; background:#F8FAFC; padding:10px; border-radius:8px; border:1px dashed #CBD5E1; margin-bottom:8px;'>"
                        f"{QR_SVG}<br>"
                        f"<span style='font-size:0.76rem; color:#475569;'>Scan via GPay / PhonePe / Paytm<br><b>UPI: shopsphere@upi</b></span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    upi_id = st.text_input("Or Enter UPI ID", placeholder="e.g. piyush@okicici", key="gw_upi")
                    if st.button(f"💳 PAY ₹{total_price:,.0f} VIA UPI", key="pay_upi_btn", width="stretch"):
                        if len(address.strip()) < 8:
                            st.warning("Delivery address cannot be empty.")
                        elif upi_id.strip() and "@" not in upi_id:
                            st.warning("Enter a valid UPI ID (e.g. name@upi) or leave empty if scanned QR.")
                        else:
                            _complete_order(cart, address, "UPI Paid", simulate_gateway=True)

                with t_card:
                    c_name = st.text_input("Cardholder Name", placeholder="Piyush Hatwalne", key="gw_cname")
                    c_num = st.text_input("Card Number", placeholder="4532 8910 2345 6789", max_chars=19, key="gw_cnum")
                    cc1, cc2 = st.columns(2)
                    c_exp = cc1.text_input("Expiry", placeholder="08/29", max_chars=5, key="gw_cexp")
                    c_cvv = cc2.text_input("CVV", type="password", placeholder="123", max_chars=4, key="gw_ccvv")
                    if st.button(f"💳 PAY ₹{total_price:,.0f} BY CARD", key="pay_card_btn", width="stretch"):
                        digits = c_num.replace(" ", "")
                        if len(address.strip()) < 8:
                            st.warning("Delivery address cannot be empty.")
