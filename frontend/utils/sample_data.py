"""TEMPORARY demo products so the storefront looks real in Phase 1.
In Phase 3 this list is replaced by a call to the backend: GET /products."""

CATEGORIES = ["All", "Electronics", "Fashion", "Home", "Books"]

PRODUCTS = [
    {"id": 1, "icon": "🎧", "name": "Wireless Headphones", "price": 1499, "vendor": "SoundHub",  "rating": 4.5, "category": "Electronics"},
    {"id": 2, "icon": "⌚", "name": "Smart Watch",         "price": 3499, "vendor": "GadgetZone", "rating": 4.4, "category": "Electronics"},
    {"id": 3, "icon": "👟", "name": "Running Shoes",       "price": 2299, "vendor": "FitStep",    "rating": 4.3, "category": "Fashion"},
    {"id": 4, "icon": "🎒", "name": "Travel Backpack",     "price": 1199, "vendor": "UrbanGear",  "rating": 4.6, "category": "Fashion"},
    {"id": 5, "icon": "🕶️", "name": "Sunglasses",          "price": 899,  "vendor": "StyleCo",    "rating": 4.1, "category": "Fashion"},
    {"id": 6, "icon": "☕", "name": "Ceramic Mug Set",     "price": 599,  "vendor": "HomeNest",   "rating": 4.2, "category": "Home"},
    {"id": 7, "icon": "💡", "name": "LED Desk Lamp",       "price": 749,  "vendor": "HomeNest",   "rating": 4.5, "category": "Home"},
    {"id": 8, "icon": "📚", "name": "Python Programming",  "price": 499,  "vendor": "BookBay",    "rating": 4.8, "category": "Books"},
]
