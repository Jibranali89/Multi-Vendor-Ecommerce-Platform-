"""Vendor dashboard: create store -> wait for approval -> manage products, orders & store."""
import requests
import streamlit as st
from utils import api_client as api
from views.common import go, detail, flash, show_flash, esc, current_role, NO_SERVER

def _category_options(categories):
    """Returns ordered (cat_ids, label_map) showing Main Category › Sub-Category."""
    mains = [c for c in categories if c.get("parent_id") is None]
    subs_by_parent = {}
    for c in categories:
        if c.get("parent_id") is not None:
            subs_by_parent.setdefault(c["parent_id"], []).append(c)

    ordered_ids = []
    labels = {}
    for m in mains:
        subs = subs_by_parent.get(m["id"], [])
        if subs:
            for s in subs:
                ordered_ids.append(s["id"])
                labels[s["id"]] = f"{m['name']}  ›  {s['name']}"
            ordered_ids.append(m["id"])
            labels[m["id"]] = f"{m['name']} (General)"
        else:
            ordered_ids.append(m["id"])
            labels[m["id"]] = m["name"]

    for c in categories:
        if c["id"] not in labels:
            ordered_ids.append(c["id"])
            labels[c["id"]] = c["name"]
    return ordered_ids, labels

def store_form():
    st.subheader("Create your store")
    st.write("Fill this once. The admin will review and approve your store.")
    with st.form("store_form"):
        name = st.text_input("Store name", key="s_name")
        desc = st.text_area("About your store", key="s_desc")
        gst = st.text_input("GST number (optional)", key="s_gst")
        sent = st.form_submit_button("Submit for approval", width="stretch")
    if sent:
        if len(name.strip()) < 3:
            st.warning("Store name must be at least 3 characters.")
            return
        r = api.vendor_apply(name.strip(), desc, gst.strip())
        if r.status_code == 201:
            flash("success", "Store submitted. Waiting for admin approval.")
            st.rerun()
        else:
            st.error(detail(r, "Could not create store"))

def store_settings_tab(store):
    st.markdown("#### Edit Store Details")
    with st.form("edit_store_form"):
        new_name = st.text_input("Store name", value=store["store_name"], key="edit_s_name")
        new_desc = st.text_area("About your store", value=store.get("description") or "", key="edit_s_desc")
        new_gst = st.text_input("GST number (optional)", value=store.get("gst_number") or "", key="edit_s_gst")
        saved = st.form_submit_button("Save store changes", width="stretch")
    if saved:
        if len(new_name.strip()) < 3:
            st.warning("Store name must be at least 3 characters.")
            return
        r = api.update_vendor_store(new_name.strip(), new_desc, new_gst)
        if r.ok:
            flash("success", "Store details updated successfully!")
            st.rerun()
        else:
            st.error(detail(r, "Could not update store details"))

def products_tab(categories):
    r = api.my_products()
    products = r.json() if r.ok else []
    if not products:
        st.info("You have no products yet. Use the ➕ Add product tab.")
        return
    st.dataframe([{"ID": p["id"], "Title": p["title"], "Brand": p.get("brand") or "-",
                   "Category": p["category_name"], "Price (₹)": p["price"], "Stock": p["stock"],
                   "Status": "Visible" if p["is_active"] else "Hidden"} for p in products],
                 width="stretch", hide_index=True)

    st.markdown("#### Edit a product")
    by_id = {p["id"]: p for p in products}
    pid = st.selectbox("Choose product", list(by_id.keys()), key="edit_pid",
                       format_func=lambda i: "#" + str(i) + " - " + by_id[i]["title"])
    p = by_id[pid]
    cat_ids, cat_labels = _category_options(categories)
    default_idx = cat_ids.index(p["category_id"]) if p["category_id"] in cat_ids else 0

    with st.form("edit_form_" + str(pid)):
        c_top1, c_top2 = st.columns([2, 1])
        title = c_top1.text_input("Title", value=p["title"], key="e_title_" + str(pid))
        brand = c_top2.text_input("Brand (optional)", value=p.get("brand") or "",
                                  placeholder="e.g. Puma, Apple, Sony", key="e_brand_" + str(pid))
        cat = st.selectbox("Category & Sub-Category", cat_ids, index=default_idx,
                           format_func=lambda i: cat_labels[i],
                           key="e_cat_" + str(pid))
        price = st.number_input("Price (₹)", min_value=1.0, value=float(p["price"]), step=1.0,
                                key="e_price_" + str(pid))
        stock = st.number_input("Stock", min_value=0, value=int(p["stock"]), step=1,
                                key="e_stock_" + str(pid))
        desc = st.text_area("Description", value=p["description"] or "", key="e_desc_" + str(pid))
        img = st.text_input("Image URL (optional)", value=p["image_url"] or "", key="e_img_" + str(pid))
        visible = st.checkbox("Visible in shop", value=p["is_active"], key="e_vis_" + str(pid))
        save = st.form_submit_button("Save changes", width="stretch")
    if save:
        r = api.update_product(pid, {"title": title, "brand": brand.strip() or None,
                                     "category_id": cat, "price": float(price),
                                     "stock": int(stock), "description": desc,
                                     "image_url": img.strip() or None, "is_active": visible})
        if r.ok:
            flash("success", "Product updated.")
            st.rerun()
        else:
            st.error(detail(r, "Could not update product"))
    if st.button("🗑 Remove this product", key="del_" + str(pid), width="stretch"):
        r = api.delete_product(pid)
        if r.ok:
            flash("success", "Product removed from the shop.")
            st.rerun()
        else:
            st.error(detail(r, "Could not remove product"))

def add_tab(categories):
    if not categories:
        st.warning("No categories yet. Ask the admin to add one.")
        return
    cat_ids, cat_labels = _category_options(categories)
    with st.form("add_form"):
        c_top1, c_top2 = st.columns([2, 1])
        title = c_top1.text_input("Product title", key="a_title")
        brand = c_top2.text_input("Brand (optional)", placeholder="e.g. Puma, Samsung, Boat", key="a_brand")
        cat = st.selectbox("Category & Sub-Category", cat_ids, key="a_cat",
                           format_func=lambda i: cat_labels[i])
        c1, c2 = st.columns(2)
        price = c1.number_input("Price (₹)", min_value=1.0, value=499.0, step=1.0, key="a_price")
        stock = c2.number_input("Stock", min_value=0, value=10, step=1, key="a_stock")
        desc = st.text_area("Description", key="a_desc")
        img = st.text_input("Image URL (optional, starts with http)", key="a_img")
        sent = st.form_submit_button("Add product", width="stretch")
    if sent:
        if len(title.strip()) < 3:
            st.warning("Title must be at least 3 characters.")
            return
        r = api.create_product({"title": title.strip(), "brand": brand.strip() or None,
                                "category_id": cat, "price": float(price),
                                "stock": int(stock), "description": desc or None,
                                "image_url": img.strip() or None})
        if r.status_code == 201:
            for k in ("a_title", "a_brand", "a_cat", "a_price", "a_stock", "a_desc", "a_img"):
                st.session_state.pop(k, None)
            flash("success", "Product added. It is now visible in the shop.")
            st.rerun()
        else:
            st.error(detail(r, "Could not add product"))

def orders_tab():
    r = api.vendor_orders()
    orders = r.json() if r.ok else []
    if not orders:
        st.info("No customer orders yet. Once buyers checkout your products, orders appear here.")
        return

    statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    for o in orders:
        with st.container(border=True):
            c1, c2, c3 = st.columns([2.5, 1.2, 1], vertical_alignment="center")
            with c1:
                st.markdown(f"**Order #{o['id']}** · Buyer: **{esc(o['buyer_name'])}** ({esc(o['buyer_email'])})")
                for it in o["items"]:
                    st.write(f"• {it['product_title']} × {it['quantity']} (₹{it['unit_price']:,.0f} each)")
                st.caption(f"📍 {o['shipping_address']} · Payment: {o['payment_method']} · **Total: ₹{o['total_amount']:,.0f}**")
            with c2:
                cur_idx = statuses.index(o["status"]) if o["status"] in statuses else 0
                new_st = st.selectbox("Status", statuses, index=cur_idx, key=f"ost_{o['id']}", label_visibility="collapsed")
            with c3:
                if st.button("Update", key=f"upd_o_{o['id']}", width="stretch"):
                    resp = api.update_order_status(o["id"], new_st)
                    if resp.ok:
                        flash("success", f"Order #{o['id']} marked as {new_st}.")
                        st.rerun()
                    else:
                        st.error(detail(resp, "Failed to update status"))

def show():
    if current_role() != "vendor":
        go("home")
    if st.button("← View shop", key="back_home3", width="stretch"):
        go("home")
    show_flash()
    try:
        r = api.vendor_me()
        if r.status_code in (403, 404):
            store_form()
            return
        store = r.json()
        st.markdown('<div class="topbar"><h2>🏪 ' + esc(store["store_name"]) + '</h2>'
                    '<span class="badge ' + store["status"] + '">' + store["status"] + '</span></div>',
                    unsafe_allow_html=True)
        if store["status"] == "pending":
            st.info("Your store is waiting for admin approval. You can add products after approval.")
            store_settings_tab(store)
            return
        if store["status"] == "suspended":
            st.error("Your store is suspended. Please contact the admin.")
            return
        categories = api.get_categories().json()
    except requests.exceptions.RequestException:
        st.error(NO_SERVER)
        return

    tab1, tab2, tab3, tab4 = st.tabs(["📦 My products", "➕ Add product", "🧾 Orders", "⚙️ Store Settings"])
    with tab1:
        products_tab(categories)
    with tab2:
        add_tab(categories)
    with tab3:
        orders_tab()
    with tab4:
        store_settings_tab(store)
