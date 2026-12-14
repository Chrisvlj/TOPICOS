from pathlib import Path

from app import db
from app.catalog_media import FALLBACK_MEDIA, PRODUCT_MEDIA, product_images
from app.models import Product, User
from app.seed import CUSTOMER_NAME, DEMO_PRODUCTS, seed_demo_data


def test_seeded_product_has_two_images(app):
    with app.app_context():
        product = Product.query.filter_by(name="Teclado mecánico").first()
        if product is None:
            product = Product(name="Teclado mecánico", description="Demo", price=10, stock=2)
            db.session.add(product)
            db.session.commit()

        images = product_images(product)

    assert [image["filename"] for image in images] == list(PRODUCT_MEDIA["Teclado mecánico"])
    assert len(images) == 2
    assert all(image["alt"] for image in images)


def test_unknown_product_uses_fallback(app):
    with app.app_context():
        product = Product(name="Producto sin imágenes", description="Demo", price=10, stock=2)
        db.session.add(product)
        db.session.commit()

        images = product_images(product)

    assert [image["filename"] for image in images] == list(FALLBACK_MEDIA)
    assert len(images) == 1
    assert "referencia" in images[0]["alt"].lower()


def test_all_media_files_exist(app):
    filenames = {filename for pair in PRODUCT_MEDIA.values() for filename in pair}
    filenames.update(FALLBACK_MEDIA)
    products_dir = Path(app.static_folder) / "img" / "products"

    for filename in filenames:
        assert (products_dir / filename).is_file(), filename


def test_product_detail_renders_css_gallery(app):
    with app.app_context():
        product = Product(name="Auriculares studio", description="Demo", price=89, stock=3)
        db.session.add(product)
        db.session.commit()
        product_id = product.id

    response = client_get(app, f"/products/{product_id}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert html.count('type="radio"') == 2
    assert "gallery-" + str(product_id) + "-1" in html
    assert "gallery-" + str(product_id) + "-2" in html
    assert "headphones-1.webp" in html
    assert "headphones-2.webp" in html
    assert "Ver imagen 2" in html


def test_admin_created_product_renders_fallback(app):
    with app.app_context():
        product = Product(name="Producto nuevo", description="Demo", price=10, stock=1)
        db.session.add(product)
        db.session.commit()
        product_id = product.id

    response = client_get(app, f"/products/{product_id}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "placeholder.webp" in html
    assert 'type="radio"' not in html


def test_seed_demo_is_idempotent(app):
    with app.app_context():
        seed_demo_data()
        seed_demo_data()

        for data in DEMO_PRODUCTS:
            assert Product.query.filter_by(name=data["name"]).count() == 1, data["name"]


def test_seed_renames_legacy_customer(app):
    with app.app_context():
        legacy = User(
            name="Cliente Demo",
            email="cliente@vulnstore.local",
            role="customer",
        )
        legacy.set_password("ClienteDemo123!")
        db.session.add(legacy)
        db.session.commit()

        seed_demo_data()

        customer = User.query.filter_by(email="cliente@vulnstore.local").one()
        assert customer.name == CUSTOMER_NAME


def test_seed_updates_legacy_copy_without_resetting_stock(app):
    with app.app_context():
        db.session.add(
            Product(
                name="Mouse inalámbrico",
                description="Mouse ergonómico.",
                price=19.50,
                stock=3,
            )
        )
        db.session.commit()

        seed_demo_data()
        seed_demo_data()

        product = Product.query.filter_by(name="Mouse inalámbrico").one()
        canonical = next(
            data["description"]
            for data in DEMO_PRODUCTS
            if data["name"] == "Mouse inalámbrico"
        )
        assert product.description == canonical
        assert product.stock == 3


def client_get(app, path):
    with app.test_client() as client:
        return client.get(path)
