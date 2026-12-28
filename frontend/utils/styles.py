"""All custom CSS lives here: Flipkart-inspired clean e-commerce UI."""
import streamlit as st

BRAND = "ShopSphere"
TAGLINE = "Explore Plus ✦ · One marketplace. Many vendors. Smart AI shopping assistant."

CSS = """
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.1rem !important; max-width: 1320px !important;}
.stApp {background: #F1F3F6 !important;}

/* Hero (left side of login page) */
.hero {
    background: linear-gradient(135deg, #2874F0 0%, #1B5AC2 65%, #123E8A 100%);
    color: white; border-radius: 16px; padding: 40px 36px; min-height: 470px;
    box-shadow: 0 14px 32px rgba(40, 116, 240, 0.25);
}
.hero h1 {font-size: 2.3rem; margin: 0 0 6px 0; color: white;}
.hero p.tag {font-size: 1.05rem; opacity: .92; margin-bottom: 26px;}
.feat {display: flex; gap: 12px; align-items: flex-start; margin: 14px 0;}
.feat .ic {background: rgba(255,255,255,.18); border-radius: 10px;
           padding: 8px 11px; font-size: 1.2rem;}
.feat b {display: block; font-size: 1rem;}
.feat span {font-size: .88rem; opacity: .9;}

/* Form card */
/* Form inside unified Auth Card */
div[data-testid="stForm"] {
    background: #FFFFFF;
    border: none !important;
    border-radius: 10px;
    padding: 4px 2px 6px 2px !important;
    box-shadow: none !important;
}


/* Primary Buttons (Flipkart Royal Blue & Orange CTA) */
div[data-testid="stButton"], div[data-testid="stFormSubmitButton"] {
    width: 100% !important;
}
div[data-testid="stButton"] button, div[data-testid="stFormSubmitButton"] button {
    width: 100% !important;
    min-width: fit-content !important;
    white-space: nowrap !important;
    border-radius: 6px !important;
    font-weight: 700 !important;
    letter-spacing: 0.2px !important;
    padding: 0.5rem 1rem !important;
    background: #2874F0 !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 2px 6px rgba(40, 116, 240, 0.22) !important;
    transition: all .15s ease !important;
}
div[data-testid="stButton"] button:hover, div[data-testid="stFormSubmitButton"] button:hover {
    background: #1B5AC2 !important;
    color: white !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(40, 116, 240, 0.35) !important;
}
div[data-testid="stButton"] button:disabled {
    background: #E2E8F0 !important;
    color: #94A3B8 !important;
    transform: none !important;
    box-shadow: none !important;
}

.stTabs [data-baseweb="tab-list"] {gap: 8px;}
.stTabs [data-baseweb="tab"] {font-weight: 700;}
.stTabs [aria-selected="true"] {color: #2874F0 !important;}

/* Dashboard & Cards */
.topbar {background: white; border-radius: 10px; padding: 16px 22px;
         border: 1px solid #E0E4EC; box-shadow: 0 2px 8px rgba(0,0,0,.04); margin-bottom: 16px;}
.topbar h2 {margin: 0; font-size: 1.45rem; color: #212121;}
.badge {display: inline-block; padding: 3px 10px; border-radius: 4px;
        font-size: .75rem; font-weight: 700; text-transform: uppercase; color: white;}
.badge.customer {background: #388E3C;}
.badge.vendor {background: #FF9F00;}
.badge.admin {background: #D32F2F;}
.card {background: white; border-radius: 10px; padding: 16px 18px;
       border: 1px solid #E0E4EC; box-shadow: 0 2px 6px rgba(0,0,0,.03);}
.card .lbl {font-size: .75rem; color: #878787; text-transform: uppercase; font-weight: 700; letter-spacing: .04em;}
.card .val {font-size: 1.2rem; font-weight: 800; color: #212121; margin-top: 4px; word-break: break-all;}

/* Flipkart Top Brand & Promo Banner */
.brand {font-size: 1.65rem; font-weight: 900; color: #2874F0; font-style: italic; letter-spacing: -0.5px; padding-top: 2px;}
.fk-banner {
    background: linear-gradient(90deg, #2874F0 0%, #1A56DB 60%, #0F3A8E 100%);
    color: white; border-radius: 10px; padding: 24px 32px; margin: 10px 0 16px 0;
    display: flex; justify-content: space-between; align-items: center;
    box-shadow: 0 6px 20px rgba(40, 116, 240, 0.22);
}
.fk-banner h2 {margin: 0 0 6px 0; color: white; font-size: 1.75rem; font-weight: 800;}
.fk-banner p {margin: 0; opacity: .92; font-size: .98rem;}
.fk-pill {
    background: #FFE500; color: #111827; font-weight: 800; font-size: .82rem;
    padding: 6px 14px; border-radius: 4px; text-transform: uppercase; letter-spacing: 0.5px;
    display: inline-block; margin-bottom: 8px;
}

/* Flipkart Product Card */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border: 1px solid #E4E7ED !important;
    border-radius: 8px !important;
    padding: 14px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,.05) !important;
    transition: transform .18s ease, box-shadow .18s ease !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 22px rgba(0, 0, 0, .12) !important;
    border-color: #CBD5E1 !important;
}

.pimg {background: #FFFFFF; border-radius: 6px; position: relative;
       height: 175px; display: flex; align-items: center; justify-content: center;
       font-size: 3.4rem; overflow: hidden; padding: 8px; border-bottom: 1px solid #F1F3F6;}
.pimg img {max-height: 155px; max-width: 100%; object-fit: contain; transition: transform .2s ease;}
div[data-testid="stVerticalBlockBorderWrapper"]:hover .pimg img {transform: scale(1.04);}

.fk-brand {font-size: 11px; font-weight: 700; color: #878787; text-transform: uppercase;
           letter-spacing: 0.5px; margin-top: 8px;}
.pname {font-weight: 600; margin-top: 2px; font-size: .98rem; color: #212121;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
.pvendor {font-size: .78rem; color: #878787; margin-top: 2px;
          white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}

.fk-rating-row {display: flex; align-items: center; gap: 8px; margin-top: 6px;}
.fk-star {background: #388E3C; color: white; font-size: .74rem; font-weight: 700;
          padding: 2px 6px; border-radius: 3px; display: inline-flex; align-items: center;}
.fk-assured {color: #2874F0; font-size: .74rem; font-weight: 800; font-style: italic;}

.fk-price-row {display: flex; align-items: baseline; gap: 8px; margin-top: 6px;}
.pprice {font-size: 1.2rem; font-weight: 800; color: #212121;}
.pmrp {font-size: .85rem; color: #878787; text-decoration: line-through;}
.poff {font-size: .82rem; font-weight: 700; color: #388E3C;}

.fk-delivery {font-size: .76rem; color: #212121; margin-top: 3px;}
.stock-ok {font-size: .76rem; color: #388E3C; font-weight: 600; margin: 4px 0 8px 0;}
.stock-low {font-size: .76rem; color: #E65100; font-weight: 700; margin: 4px 0 8px 0;}
.stock-out {font-size: .76rem; color: #D32F2F; font-weight: 700; margin: 4px 0 8px 0;}

/* Category & Sub-Category Strip (Hide radio circles completely) */
div[data-testid="stRadio"] > div[role="radiogroup"],
div[data-testid="stRadio"] > div {
    display: flex !important;
    flex-direction: row !important;
    gap: 8px !important;
    flex-wrap: wrap !important;
}
div[data-testid="stRadio"] label {
    background: #FFFFFF !important;
    border: 1px solid #DCDFE6 !important;
    border-radius: 6px !important;
    padding: 7px 16px !important;
    margin: 0 !important;
    cursor: pointer !important;
    box-shadow: 0 1px 2px rgba(0,0,0,.04) !important;
    transition: all .15s ease !important;
}
div[data-testid="stRadio"] label:hover {
    border-color: #2874F0 !important;
    color: #2874F0 !important;
}
/* Hide outer & inner radio circle across all Streamlit versions */
div[data-testid="stRadio"] label > div:first-child,
div[data-testid="stRadio"] input[type="radio"] {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
}
div[data-testid="stRadio"] label:has(input:checked) {
    background: #2874F0 !important;
    border-color: #2874F0 !important;
    box-shadow: 0 3px 10px rgba(40, 116, 240, 0.28) !important;
}
div[data-testid="stRadio"] label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

.vrow {background: white; border: 1px solid #E0E4EC; border-radius: 8px; padding: 12px 16px; margin: 6px 0;}
.vrow b {font-size: 1.02rem;}
.vrow .meta {font-size: .82rem; color: #878787;}
.badge.pending {background: #FF9F00;}
.badge.approved {background: #388E3C;}
.badge.suspended {background: #D32F2F;}
.empty {text-align: center; padding: 48px 10px; background: white; border-radius: 10px; color: #878787;}

.stTextInput input, .stTextArea textarea, .stNumberInput input {border-radius: 6px !important;}
div[data-baseweb="select"] > div {border-radius: 6px !important;}

/* Verification result */
.vbox {background: white; border-radius: 16px; padding: 42px 30px; text-align: center;
       box-shadow: 0 10px 28px rgba(0,0,0,.08); max-width: 520px; margin: 30px auto 14px auto;}
.vbox .big {font-size: 3.4rem;}
.vbox h2 {margin: 8px 0 4px 0;}
.vbox p {color: #878787;}
</style>
"""

def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)
