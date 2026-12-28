"""Page shown after the user clicks the link in the verification email."""
import streamlit as st
from views.common import go, esc

def show():
    result = st.session_state.get("verify_result")
    if not result:
        go("home")
    ok, message = result
    if ok:
        icon, title = "✅", "Email verified"
    else:
        icon, title = "⚠️", "Verification failed"
    st.markdown('<div class="vbox"><div class="big">' + icon + '</div><h2>' + title + '</h2>'
                '<p>' + esc(message) + '</p></div>', unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        if st.button("Go to Login" if ok else "Back to Login", key="verify_login"):
            st.session_state.pop("verify_result", None)
            go("auth")
