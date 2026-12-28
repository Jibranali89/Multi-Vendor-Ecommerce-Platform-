"""My Account page: profile details, edit profile, change password & customer order history."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, logout, logged_in, esc, detail, flash, show_flash, NO_SERVER

STATUS_COLORS = {
    "pending": "#FF9F00",
    "confirmed": "#2874F0",
    "shipped": "#6C4CF1",
    "delivered": "#388E3C",
    "cancelled": "#D32F2F",
}

def orders_section():
    st.markdown("### 📦 My Orders")
    r = api.my_orders()
    orders = r.json() if r.ok else []
    if not orders:
        st.info("You haven't placed any orders yet. Visit the shop to order your favorite items!")
        return

    for o in orders:
        color = STATUS_COLORS.get(o["status"], "#2874F0")
        with st.container(border=True):
            h1, h2 = st.columns([3, 1], vertical_alignment="center")
            h1.markdown(
                f"**Order #{o['id']}** · Seller: **{esc(o['vendor_name'])}** · "
                f"Payment: `{esc(o['payment_method'])}`"
            )
            h2.markdown(
                f"<div style='text-align:right;'><span style='background:{color}; color:white; "
                f"padding:3px 10px; border-radius:4px; font-size:0.78rem; font-weight:700;'>"
                f"{o['status'].upper()}</span></div>",
                unsafe_allow_html=True,
            )
            for it in o["items"]:
                st.write(f"• {it['product_title']} × {it['quantity']} — ₹{it['unit_price'] * it['quantity']:,.0f}")
            st.caption(f"📍 Delivery Address: {o['shipping_address']}  |  **Total Paid: ₹{o['total_amount']:,.0f}**")

def show():
    if not logged_in():
        go("auth")
    if st.button("← Back to shop", key="back_home2", width="stretch"):
        go("home")
    show_flash()
    try:
        r = api.me()
    except requests.exceptions.RequestException:
        st.error(NO_SERVER)
        return
    if not r.ok:
        logout()
    user = r.json()
    role = user["role"]

    st.markdown('<div class="topbar"><h2>👋 Welcome, ' + esc(user["full_name"]) + '</h2>'
                '<span class="badge ' + role + '">' + role + '</span></div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    for col, label, value in [(c1, "Email", user["email"]),
                              (c2, "Phone", user.get("phone") or "Not set"),
                              (c3, "Account type", role.capitalize()),
                              (c4, "User ID", "#" + str(user["id"]))]:
        col.markdown('<div class="card"><div class="lbl">' + label + '</div>'
                     '<div class="val">' + esc(value) + '</div></div>', unsafe_allow_html=True)

    st.divider()
    orders_section()
    st.divider()

    col_left, col_right = st.columns(2, gap="large")
    with col_left:
        st.markdown("#### ✏️ Edit Profile")
        with st.form("edit_profile_form"):
            new_name = st.text_input("Full Name", value=user["full_name"], key="prof_name")
            new_phone = st.text_input("Phone Number (optional)", value=user.get("phone") or "",
                                      placeholder="e.g. +91 9876543210", key="prof_phone")
            save_prof = st.form_submit_button("Save Profile Changes", width="stretch")
        if save_prof:
            if len(new_name.strip()) < 2:
                st.warning("Full name must be at least 2 characters.")
            else:
                try:
                    resp = api.update_profile(new_name.strip(), new_phone.strip())
                    if resp.ok:
                        flash("success", "Profile updated successfully!")
                        st.rerun()
                    else:
                        st.error(detail(resp, "Could not update profile"))
                except requests.exceptions.RequestException:
                    st.error(NO_SERVER)

    with col_right:
        st.markdown("#### 🔐 Change Password")
        with st.form("change_pwd_form"):
            cur_pwd = st.text_input("Current Password", type="password", key="cur_pwd")
            new_pwd = st.text_input("New Password (min 6 characters)", type="password", key="new_pwd")
            conf_pwd = st.text_input("Confirm New Password", type="password", key="conf_pwd")
            save_pwd = st.form_submit_button("Update Password", width="stretch")
        if save_pwd:
            if not cur_pwd or not new_pwd:
                st.warning("Please fill all password fields.")
            elif len(new_pwd) < 6:
                st.warning("New password must be at least 6 characters.")
            elif new_pwd != conf_pwd:
                st.error("New password and confirm password do not match.")
            else:
                try:
                    resp = api.change_password(cur_pwd, new_pwd)
                    if resp.ok:
                        for k in ("cur_pwd", "new_pwd", "conf_pwd"):
                            st.session_state.pop(k, None)
                        flash("success", "Password changed successfully!")
                        st.rerun()
                    else:
                        st.error(detail(resp, "Could not change password"))
                except requests.exceptions.RequestException:
                    st.error(NO_SERVER)
