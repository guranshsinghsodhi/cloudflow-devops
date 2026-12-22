import os
import socket
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

# The order of statuses an order moves through.
STATUSES = ["placed", "packed", "shipped", "delivered"]


class MemoryStore:
    """Keeps orders in memory. Used on your laptop and in tests."""

    def __init__(self):
        self.orders = {}

    def save(self, order):
        self.orders[order["id"]] = order

    def get(self, order_id):
        return self.orders.get(order_id)

    def list(self):
        return list(self.orders.values())


class DynamoStore:
    """Keeps orders in a DynamoDB table. Used on AWS."""

    def __init__(self, table_name):
        import boto3

        region = os.environ.get("AWS_REGION", "ap-south-1")
        self.table = boto3.resource("dynamodb", region_name=region).Table(table_name)

    def save(self, order):
        self.table.put_item(Item=order)

    def get(self, order_id):
        item = self.table.get_item(Key={"id": order_id}).get("Item")
        return self._clean(item) if item else None

    def list(self):
        items = self.table.scan().get("Items", [])
        return [self._clean(item) for item in items]

    @staticmethod
    def _clean(item):
        # DynamoDB returns numbers as Decimal; turn quantity back into an int
        item["quantity"] = int(item["quantity"])
        return item


# Pick the storage from the environment:
# TABLE_NAME set -> DynamoDB, not set -> memory
TABLE_NAME = os.environ.get("TABLE_NAME")
store = DynamoStore(TABLE_NAME) if TABLE_NAME else MemoryStore()


def now():
    return datetime.now(timezone.utc).isoformat()


@app.get("/api/health")
def health():
    return jsonify(status="ok", version=os.environ.get("APP_VERSION", "dev"))

@app.get("/api/orders")
def list_orders():
    return jsonify(orders=store.list(), served_by=socket.gethostname())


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
    store.save(order)
    return jsonify(order), 201


@app.get("/api/orders/<order_id>")
def track_order(order_id):
    order = store.get(order_id)
    if order is None:
        return jsonify(error="order not found"), 404
    return jsonify(order=order, served_by=socket.gethostname())


@app.patch("/api/orders/<order_id>")
def update_status(order_id):
    order = store.get(order_id)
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
    store.save(order)
    return jsonify(order)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)