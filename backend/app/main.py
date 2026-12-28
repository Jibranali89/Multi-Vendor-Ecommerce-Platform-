from fastapi import FastAPI
from app.core.database import Base, engine
import app.models  # noqa: F401  (registers all tables including orders)
from app.routers import auth, categories, vendors, products, admin, orders, chat

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Multivendor E-commerce API", version="0.3.0")
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(vendors.router)
app.include_router(products.router)
app.include_router(admin.router)
app.include_router(orders.router)
app.include_router(chat.router)

@app.get("/")
def health():
    return {"status": "ok"}

