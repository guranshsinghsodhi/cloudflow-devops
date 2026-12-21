import boto3
from moto import mock_aws

import app as app_module


@mock_aws
def test_orders_are_saved_in_dynamodb(monkeypatch):
    # Create a fake DynamoDB table (moto pretends to be AWS, nothing real is touched)
    dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")
    dynamodb.create_table(
        TableName="test-orders",
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    monkeypatch.setattr(app_module, "store", app_module.DynamoStore("test-orders"))
    client = app_module.app.test_client()

    order_id = client.post("/api/orders", json={"item": "Phone", "quantity": 2}).get_json()["id"]
    client.patch(f"/api/orders/{order_id}", json={"status": "shipped"})

    # Read straight from the table to prove it was really saved there
    saved = dynamodb.Table("test-orders").get_item(Key={"id": order_id})["Item"]
    assert saved["item"] == "Phone"
    assert saved["status"] == "shipped"

    # And the API returns quantity as a normal number
    order = client.get(f"/api/orders/{order_id}").get_json()["order"]
    assert order["quantity"] == 2