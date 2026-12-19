from app import app


def get_client():
    app.config["TESTING"] = True
    return app.test_client()


def place(client, item="Laptop", quantity=1):
    return client.post("/api/orders", json={"item": item, "quantity": quantity})


def test_health_returns_ok():
    response = get_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_place_order_starts_as_placed():
    response = place(get_client())
    assert response.status_code == 201
    assert response.get_json()["status"] == "placed"


def test_track_order():
    client = get_client()
    order_id = place(client).get_json()["id"]

    response = client.get(f"/api/orders/{order_id}")
    assert response.status_code == 200
    assert response.get_json()["order"]["item"] == "Laptop"


def test_order_moves_forward():
    client = get_client()
    order_id = place(client).get_json()["id"]

    response = client.patch(f"/api/orders/{order_id}", json={"status": "shipped"})
    assert response.status_code == 200
    assert response.get_json()["status"] == "shipped"


def test_order_cannot_go_backwards():
    client = get_client()
    order_id = place(client).get_json()["id"]
    client.patch(f"/api/orders/{order_id}", json={"status": "delivered"})

    response = client.patch(f"/api/orders/{order_id}", json={"status": "packed"})
    assert response.status_code == 400


def test_order_without_item_fails():
    response = get_client().post("/api/orders", json={"quantity": 2})
    assert response.status_code == 400


def test_unknown_order_returns_404():
    response = get_client().get("/api/orders/does-not-exist")
    assert response.status_code == 404 