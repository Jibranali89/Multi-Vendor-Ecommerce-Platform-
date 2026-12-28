# Import every model here so Base.metadata knows about all tables.
from app.models.user import User, Role  # noqa: F401
from app.models.vendor import Vendor, VendorStatus  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.order import Order, OrderItem, OrderStatus  # noqa: F401

