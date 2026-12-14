from app.models import Product

def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"VulnStore" in response.data

def test_product_detail_loads(client):
    response = client.get("/products/1")
    assert response.status_code == 200

def test_login_page_loads(client):
    response = client.get("/auth/login")
    assert response.status_code == 200

def test_admin_requires_authentication(client):
    response = client.get("/admin/")
    assert response.status_code in (302, 401)

def test_customer_cannot_access_admin(client):
    client.post("/auth/login", data={
        "email": "customer@test.local",
        "password": "CustomerPassword123!"
    })
    response = client.get("/admin/")
    assert response.status_code == 403
