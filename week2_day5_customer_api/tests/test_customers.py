def payload(email="arun@example.com"):
    return {"name": "Arun", "email": email, "phone": "9876543210", "city": "Chennai"}

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_customer_crud_and_pagination(client):
    created = client.post("/customers", json=payload())
    assert created.status_code == 201
    customer_id = created.json()["id"]
    assert client.get("/customers?page=1&per_page=10").status_code == 200
    assert len(client.get("/customers").json()) == 1
    assert client.get(f"/customers/{customer_id}").status_code == 200
    updated = client.put(f"/customers/{customer_id}", json={"city": "Coimbatore"})
    assert updated.status_code == 200
    assert updated.json()["city"] == "Coimbatore"
    assert client.delete(f"/customers/{customer_id}").status_code == 204
    assert client.get(f"/customers/{customer_id}").status_code == 404

def test_duplicate_email_returns_409(client):
    assert client.post("/customers", json=payload()).status_code == 201
    assert client.post("/customers", json=payload()).status_code == 409

def test_unknown_customer_returns_404(client):
    assert client.get("/customers/999").status_code == 404
    assert client.put("/customers/999", json={"city": "Madurai"}).status_code == 404
    assert client.delete("/customers/999").status_code == 404

def test_validation_returns_422(client):
    assert client.post("/customers", json={"name": "", "email": "not-an-email"}).status_code == 422

def test_customer_routes_require_api_key_in_real_dependency(client):
    # Test the actual auth dependency separately by removing its override.
    from src.auth import require_api_key
    client.app.dependency_overrides.pop(require_api_key, None)
    assert client.get("/customers").status_code == 401
    assert client.get("/customers", headers={"X-API-Key": "wrong"}).status_code == 403
