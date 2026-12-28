"""Admin panel: platform stats, approve / suspend vendors, view buyers, manage categories."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, detail, flash, show_flash, esc, current_role, NO_SERVER

def stats_header():
    r = api.admin_stats()
    if not r.ok:
        return
    s = r.json()
    cards = [
        ("👥 Total Buyers", s.get("total_buyers", 0)),
        ("🏪 Stores (Appr/Tot)", f"{s.get('approved_vendors', 0)}/{s.get('total_vendors', 0)}"),
        ("📦 Products", s.get("active_products", 0)),
        ("🧾 Total Orders", s.get("total_orders", 0)),
        ("💰 Revenue", f"₹{s.get('total_revenue', 0):,.0f}"),
    ]
    cols = st.columns(5)
    for col, (label, val) in zip(cols, cards):
        col.markdown(
            '<div class="card"><div class="lbl">' + label + '</div>'
            '<div class="val">' + str(val) + '</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")

def vendors_tab():
    choice = st.selectbox("Show vendors", ["pending", "approved", "suspended", "all"], key="v_filter")
    r = api.admin_vendors(None if choice == "all" else choice)
    vendors = r.json() if r.ok else []
    if not vendors:
        st.info("No " + ("" if choice == "all" else choice + " ") + "vendors.")
        return
    for v in vendors:
        left, a, b = st.columns([5, 1.2, 1.2])
        left.markdown('<div class="vrow"><b>' + esc(v["store_name"]) + '</b> '
                      '<span class="badge ' + v["status"] + '">' + v["status"] + '</span>'
                      '<div class="meta">Owner: ' + esc(v["owner_name"]) + ' (' + esc(v["owner_email"]) + ')'
                      + (' · GST: ' + esc(v["gst_number"]) if v["gst_number"] else '') + '</div></div>',
                      unsafe_allow_html=True)
        if v["status"] != "approved":
            if a.button("✅ Approve", key="ap_" + str(v["id"]), width="stretch"):
                resp = api.admin_set_vendor_status(v["id"], "approved")
                flash("success" if resp.ok else "error",
                      v["store_name"] + " approved." if resp.ok else detail(resp, "Failed"))
                st.rerun()
        if v["status"] != "suspended":
            if b.button("⛔ Suspend", key="su_" + str(v["id"]), width="stretch"):
                resp = api.admin_set_vendor_status(v["id"], "suspended")
                flash("success" if resp.ok else "error",
                      v["store_name"] + " suspended." if resp.ok else detail(resp, "Failed"))
                st.rerun()

def buyers_tab():
    r = api.admin_buyers()
    buyers = r.json() if r.ok else []
    if not buyers:
        st.info("No buyers registered yet.")
        return
    st.dataframe(
        [
            {
                "ID": "#" + str(b["id"]),
                "Full Name": b["full_name"],
                "Email": b["email"],
                "Phone": b.get("phone") or "-",
                "Email Verified": "Yes ✅" if b.get("is_verified") else "Pending ⏳",
            }
            for b in buyers
        ],
        width="stretch",
        hide_index=True,
    )

def categories_tab():
    cats = api.get_categories().json()
    mains = [c for c in cats if c.get("parent_id") is None]
    subs_by_parent = {}
    for c in cats:
        pid = c.get("parent_id")
        if pid is not None:
            subs_by_parent.setdefault(pid, []).append(c)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("#### 1. Add New Main Category")
        with st.form("main_cat_form"):
            m_name = st.text_input("Main Category Name", placeholder="e.g. Beauty, Books, Groceries", key="m_cat_name")
            m_sent = st.form_submit_button("➕ Add Main Category", width="stretch")
        if m_sent:
            if len(m_name.strip()) < 2:
                st.warning("Name must be at least 2 characters.")
            else:
                r = api.create_category(m_name.strip(), None)
                if r.status_code == 201:
                    st.session_state.pop("m_cat_name", None)
                    flash("success", f"Main category '{m_name.strip()}' added.")
                    st.rerun()
                else:
                    st.error(detail(r, "Could not add main category"))

    with col2:
        st.markdown("#### 2. Add New Sub-Category")
        if not mains:
            st.info("Pehle left side se ek Main Category banayein.")
        else:
            parent_ids = [m["id"] for m in mains]
            parent_map = {m["id"]: m["name"] for m in mains}
            with st.form("sub_cat_form"):
                p_id = st.selectbox("Select Main Category", parent_ids, format_func=lambda i: parent_map[i], key="s_parent_id")
                s_name = st.text_input("Sub-Category Name", placeholder="e.g. Footwear, Mobiles", key="s_cat_name")
                s_sent = st.form_submit_button("➕ Add Sub-Category", width="stretch")
            if s_sent:
                if len(s_name.strip()) < 2:
                    st.warning("Name must be at least 2 characters.")
                else:
                    r = api.create_category(s_name.strip(), p_id)
                    if r.status_code == 201:
                        st.session_state.pop("s_cat_name", None)
                        flash("success", f"Sub-category '{s_name.strip()}' added.")
                        st.rerun()
                    else:
                        st.error(detail(r, "Could not add sub-category"))

    st.divider()
    st.markdown("#### Existing Categories & Sub-Categories")
    if mains:
        for m in mains:
            sub_list = subs_by_parent.get(m["id"], [])
            sub_text = ", ".join(s["name"] for s in sub_list) if sub_list else "No sub-categories yet"
            st.markdown(f"- **{esc(m['name'])}** → {esc(sub_text)}")
    else:
        st.info("No categories yet.")

def show():
    if current_role() != "admin":
        go("home")
    if st.button("← View shop", key="back_home4", width="stretch"):
        go("home")
    show_flash()
    st.markdown('<div class="topbar"><h2>🛠 Admin panel</h2>'
                '<span class="badge admin">admin</span></div>', unsafe_allow_html=True)
    try:
        stats_header()
        t1, t2, t3 = st.tabs(["🏪 Vendors", "👥 Buyers", "🗂 Categories"])
        with t1:
            vendors_tab()
        with t2:
            buyers_tab()
        with t3:
            categories_tab()
    except requests.exceptions.RequestException:
        st.error(NO_SERVER)
