"""Single place where Streamlit talks to FastAPI."""
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"
TIMEOUT = 10

def _headers():
    token = st.session_state.get("token")
    return {"Authorization": "Bearer " + token} if token else {}

# ---- auth & profile ----
def register(email, password, full_name, role):
    return requests.post(API_URL + "/auth/register", timeout=TIMEOUT, json={
        "email": email, "password": password, "full_name": full_name, "role": role})

def login(email, password):
    return requests.post(API_URL + "/auth/login", timeout=TIMEOUT,
                         data={"username": email, "password": password})

def me():
    return requests.get(API_URL + "/auth/me", headers=_headers(), timeout=TIMEOUT)

def update_profile(full_name, phone):
    return requests.put(API_URL + "/auth/me", headers=_headers(), timeout=TIMEOUT, json={
        "full_name": full_name, "phone": phone or None})

def change_password(current_password, new_password):
    return requests.post(API_URL + "/auth/change-password", headers=_headers(), timeout=TIMEOUT, json={
        "current_password": current_password, "new_password": new_password})

# ---- public shop ----
def get_categories():
    return requests.get(API_URL + "/categories", timeout=TIMEOUT)

def get_brands():
    return requests.get(API_URL + "/products/brands", timeout=TIMEOUT)

def get_products(category_id=None, q=None, brand=None):
    params = {}
    if category_id:
        params["category_id"] = category_id
    if q:
        params["q"] = q
    if brand:
        params["brand"] = brand
    return requests.get(API_URL + "/products", params=params, timeout=TIMEOUT)

# ---- orders & checkout ----
def place_order(items, shipping_address, payment_method):
    return requests.post(API_URL + "/orders/checkout", headers=_headers(), timeout=TIMEOUT, json={
        "items": items,
        "shipping_address": shipping_address,
        "payment_method": payment_method,
    })

def my_orders():
    return requests.get(API_URL + "/orders/mine", headers=_headers(), timeout=TIMEOUT)

def vendor_orders():
    return requests.get(API_URL + "/orders/vendor", headers=_headers(), timeout=TIMEOUT)

def update_order_status(order_id, status):
    return requests.patch(API_URL + "/orders/" + str(order_id) + "/status",
                          headers=_headers(), json={"status": status}, timeout=TIMEOUT)

# ---- vendor ----
def vendor_me():
    return requests.get(API_URL + "/vendors/me", headers=_headers(), timeout=TIMEOUT)

def vendor_apply(store_name, description, gst_number):
    return requests.post(API_URL + "/vendors/apply", headers=_headers(), timeout=TIMEOUT, json={
        "store_name": store_name, "description": description or None,
        "gst_number": gst_number or None})

def update_vendor_store(store_name, description, gst_number):
    return requests.put(API_URL + "/vendors/me", headers=_headers(), timeout=TIMEOUT, json={
        "store_name": store_name,
        "description": description or "",
        "gst_number": gst_number or "",
    })

def my_products():
    return requests.get(API_URL + "/products/mine", headers=_headers(), timeout=TIMEOUT)

def create_product(data):
    return requests.post(API_URL + "/products", headers=_headers(), json=data, timeout=TIMEOUT)

def update_product(product_id, data):
    return requests.put(API_URL + "/products/" + str(product_id), headers=_headers(),
                        json=data, timeout=TIMEOUT)

def delete_product(product_id):
    return requests.delete(API_URL + "/products/" + str(product_id), headers=_headers(),
                           timeout=TIMEOUT)

# ---- admin ----
def admin_stats():
    return requests.get(API_URL + "/admin/stats", headers=_headers(), timeout=TIMEOUT)

def admin_buyers():
    return requests.get(API_URL + "/admin/buyers", headers=_headers(), timeout=TIMEOUT)

def admin_vendors(status=None):
    params = {"status": status} if status else {}
    return requests.get(API_URL + "/admin/vendors", params=params, headers=_headers(), timeout=TIMEOUT)

def admin_set_vendor_status(vendor_id, status):
    return requests.patch(API_URL + "/admin/vendors/" + str(vendor_id) + "/status",
                          headers=_headers(), json={"status": status}, timeout=TIMEOUT)

def create_category(name, parent_id=None):
    payload = {"name": name}
    if parent_id is not None:
        payload["parent_id"] = parent_id
    return requests.post(API_URL + "/categories", headers=_headers(), json=payload,
                         timeout=TIMEOUT)

# ---- email verification ----
def verify_email(token):
    return requests.post(API_URL + "/auth/verify", json={"token": token}, timeout=TIMEOUT)

def resend_verification(email):
    return requests.post(API_URL + "/auth/resend-verification", json={"email": email},
                         timeout=TIMEOUT)
# ---- chatbot ----
def ask_chatbot(message: str):
    return requests.post(API_URL + "/chat", headers=_headers(), json={"message": message},
                         timeout=50)