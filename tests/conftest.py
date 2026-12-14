import pytest
from app import create_app, db
from app.models import User, Product

@pytest.fixture()
def app():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        db.create_all()
        admin = User(name="Admin", email="admin@test.local", role="admin")
        admin.set_password("AdminPassword123!")
        customer = User(name="Customer", email="customer@test.local", role="customer")
        customer.set_password("CustomerPassword123!")
        db.session.add_all([admin, customer, Product(name="Demo", description="Demo product", price=10, stock=5)])
        db.session.commit()
    yield app
    with app.app_context():
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()
