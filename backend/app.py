import os
import socket
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

# The order of statuses an order moves through.
STATUSES = ["placed", "packed", "shipped", "delivered"]

# Temporary storage: lives in memory, disappears when the app stops.
# We will replace this with DynamoDB later.
orders = {}     


def now():
    return datetime.now(timezone.utc).isoformat()


@app.get("/api/health")
def health():
    return jsonify(status="broken")


@app.get("/api/orders")
def list_orders():
    return jsonify(orders=list(orders.values()), served_by=socket.gethostname())


@app.post("/api/orders")
def place_order():
    data = request.get_json(silent=True) or {}
    item = (data.get("item") or "").strip()
    quantity = data.get("quantity", 1)

    if not item:
        return jsonify(error="item is required"), 400
    if not isinstance(quantity, int) or quantity < 1:
        return jsonify(error="quantity must be a whole number of 1 or more"), 400

    order = {
        "id": str(uuid.uuid4()),
        "item": item,
        "quantity": quantity,
        "status": "placed",
        "updated_at": now(),
    }
    orders[order["id"]] = order
    return jsonify(order), 201


@app.get("/api/orders/<order_id>")
def track_order(order_id):
    order = orders.get(order_id)
    if order is None:
        return jsonify(error="order not found"), 404
    return jsonify(order=order, served_by=socket.gethostname())


@app.patch("/api/orders/<order_id>")
def update_status(order_id):
    order = orders.get(order_id)
    if order is None:
        return jsonify(error="order not found"), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in STATUSES:
        return jsonify(error=f"status must be one of {STATUSES}"), 400

    # An order can only move forward: placed -> packed -> shipped -> delivered
    if STATUSES.index(new_status) <= STATUSES.index(order["status"]):
        return jsonify(error=f"order is already {order['status']}"), 400

    order["status"] = new_status
    order["updated_at"] = now()
    return jsonify(order)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)