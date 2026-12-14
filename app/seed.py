"""Datos de demostración idempotentes para VulnStore."""

from app import db
from app.models import Product, User

CUSTOMER_NAME = "Marina López"
LEGACY_CUSTOMER_NAMES = {"Cliente Demo"}

LEGACY_DESCRIPTIONS = {
    "Teclado mecánico": {"Teclado compacto para escritorio."},
    "Mouse inalámbrico": {"Mouse ergonómico."},
    "Monitor 24 pulgadas": {"Monitor Full HD."},
}

DEMO_PRODUCTS = [
    {
        "name": "Teclado mecánico",
        "description": "Teclado compacto 75 % con switches táctiles y perfil bajo. Para escribir todo el día sin ruido innecesario.",
        "price": 39.99,
        "stock": 12,
    },
    {
        "name": "Mouse inalámbrico",
        "description": "Mouse ergonómico de 2.4 GHz, silencioso y con batería para semanas.",
        "price": 19.50,
        "stock": 20,
    },
    {
        "name": "Monitor 24 pulgadas",
        "description": "Monitor Full HD de 24 pulgadas con marco fino y montaje VESA.",
        "price": 129.00,
        "stock": 8,
    },
    {
        "name": "Auriculares studio",
        "description": "Auriculares cerrados con almohadillas de memoria y cable extraíble.",
        "price": 89.00,
        "stock": 6,
    },
    {
        "name": "Hub USB-C",
        "description": "Hub de aluminio con HDMI, USB-A y lector de tarjetas. Todo en un solo cable.",
        "price": 49.00,
        "stock": 15,
    },
    {
        "name": "Lámpara de escritorio",
        "description": "Lámpara articulada con luz cálida regulable y base compacta.",
        "price": 59.00,
        "stock": 5,
    },
]


def seed_demo_data():
    """Crea las cuentas y los productos demo sin duplicar registros."""

    if not User.query.filter_by(email="admin@vulnstore.local").first():
        admin = User(name="Administrador", email="admin@vulnstore.local", role="admin")
        admin.set_password("AdminDemo123!")
        db.session.add(admin)
    customer = User.query.filter_by(email="cliente@vulnstore.local").first()
    if customer is None:
        customer = User(name=CUSTOMER_NAME, email="cliente@vulnstore.local", role="customer")
        customer.set_password("ClienteDemo123!")
        db.session.add(customer)
    elif customer.name in LEGACY_CUSTOMER_NAMES:
        customer.name = CUSTOMER_NAME
    for data in DEMO_PRODUCTS:
        product = Product.query.filter_by(name=data["name"]).first()
        if product is None:
            db.session.add(Product(**data))
        elif product.description in LEGACY_DESCRIPTIONS.get(data["name"], set()):
            # Actualiza solo el texto antiguo del seed; no toca stock ni precio.
            product.description = data["description"]
    db.session.commit()
