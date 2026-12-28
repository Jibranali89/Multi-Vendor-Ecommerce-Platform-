"""Flipkart-style Split Auth Card: Compact, No Duplicate Bars, Crisp CTAs."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, detail, NO_SERVER

LANDING = {"vendor": "vendor", "admin": "admin"}

AUTH_CSS = """
<style>
/* Compact centered container */
.fk-auth-wrap {
    max-width: 820px;
    margin: 12px auto 0 auto;
}
/* Flipkart Orange CTA inside Auth */
.fk-orange-btn button {
    background: #FB641B !important;
    color: #FFFFFF !important;
    border-radius: 4px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 1rem !important;
    box-shadow: 0 2px 6px rgba(251, 100, 27, 0.35) !important;
}
.fk-orange-btn button:hover {
    background: #E55812 !important;
}
/* Small subtle back button */
.fk-back-btn button {
    background: #FFFFFF !important;
    color: #2874F0 !important;
    border: 1px solid #DCDFE6 !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
.fk-back-btn button:hover {
    background: #F0F5FF !important;
}
</style>
"""

def resend_box():
    email = st.session_state.get("unverified_email")
    if not email:
        return
    st.warning("📧 Please verify your email (" + email + "). Open the link we sent (check Spam too), then log in.")
    if st.button("Resend verification email", key="resend_btn", width="stretch"):
        try:
            r = api.resend_verification(email)
            if r.ok:
                st.success(r.json()["detail"])
            else:
                st.error(detail(r, "Could not resend"))
        except requests.exceptions.RequestException:
            st.error(NO_SERVER)

def login_tab():
    with st.form("login_form", border=False):
        email = st.text_input("Enter Email", key="l_email", placeholder="you@example.com")
        pwd = st.text_input("Enter Password", type="password", key="l_pwd", placeholder="••••••••")
        st.caption("By continuing, you agree to ShopSphere's Terms of Use and Privacy Policy.")
        st.markdown('<div class="fk-orange-btn">', unsafe_allow_html=True)
        submitted = st.form_submit_button("LOGIN", width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        if not email or not pwd:
            st.warning("Please enter email and password.")
        else:
            try:
                r = api.login(email, pwd)
                if r.ok:
                    st.session_state.token = r.json()["access_token"]
                    st.session_state.role = r.json()["role"]
                    st.session_state.pop("unverified_email", None)
                    go(LANDING.get(st.session_state.role, "home"))
                elif r.status_code == 403 and "not verified" in detail(r, "").lower():
                    st.session_state.unverified_email = email
                else:
                    st.error(detail(r, "Login failed"))
            except requests.exceptions.RequestException:
                st.error(NO_SERVER)
    resend_box()

def register_tab():
    with st.form("register_form", border=False):
        c1, c2 = st.columns([1.3, 1])
        name = c1.text_input("Full Name", key="r_name", placeholder="Rahul Sharma")
        role = c2.selectbox(
            "Account Type",
            ["customer", "vendor"],
            format_func=lambda r: "Buyer" if r == "customer" else "Seller (Vendor)",
            key="r_role",
        )
        c3, c4 = st.columns(2)
        email = c3.text_input("Email Address", key="r_email", placeholder="you@example.com")
        pwd = c4.text_input("Set Password", type="password", key="r_pwd", placeholder="Min 6 chars")
        st.markdown('<div class="fk-orange-btn">', unsafe_allow_html=True)
        created = st.form_submit_button("CONTINUE & CREATE ACCOUNT", width="stretch")
        st.markdown('</div>', unsafe_allow_html=True)

    if created:
        if not (name and email and pwd):
            st.warning("Please fill all fields.")
            return
        try:
            r = api.register(email, pwd, name, role)
        except requests.exceptions.RequestException:
            st.error(NO_SERVER)
            return
        if r.status_code == 201:
            for k in ("r_name", "r_email", "r_pwd", "r_role"):
                st.session_state.pop(k, None)
            st.session_state.unverified_email = email
            st.session_state.just_registered = email
            st.rerun()
        else:
            st.error(detail(r, "Could not create account (check email and password length)"))
def show():
    st.markdown(AUTH_CSS, unsafe_allow_html=True)

    if st.button("← Back to Shop", key="back_home", width="stretch"):
        go("home")

    _, mid, _ = st.columns([0.6, 2.8, 0.6])
    with mid:
        notice = st.session_state.pop("notice", None)
        if notice:
            st.info(notice)

        done_email = st.session_state.pop("just_registered", None)
        if done_email:
            st.success("Account created! Verification link sent to " + done_email + ". Verify and login below.")

        with st.container(border=True):
            left_panel, right_panel = st.columns([1.05, 1.55], gap="large")

            with left_panel:
                st.markdown(
                    '<div style="background:#2874F0; color:white; border-radius:8px; '
                    'padding:32px 24px; height:360px; display:flex; flex-direction:column; '
                    'justify-content:space-between;">'
                    '<div>'
                    '<h2 style="color:white; margin:0 0 12px 0; font-size:1.65rem; font-weight:800;">Login & Signup</h2>'
                    '<p style="color:#DBEAFF; font-size:0.95rem; line-height:1.5; margin:0;">'
                    'Get access to your Orders, Wishlist, Vendor Store and AI Recommendations.'
                    '</p>'
                    '</div>'
                    '<div style="text-align:center; font-size:3.5rem; opacity:0.9;">🛒</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

            with right_panel:
                tab_login, tab_reg = st.tabs(["🔑 Existing User? Login", "📝 New User? Sign Up"])
                with tab_login:
                    login_tab()
                with tab_reg:
                    register_tab()
