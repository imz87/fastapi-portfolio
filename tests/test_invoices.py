from fastapi.testclient import TestClient


def test_invoice_echoes_customer_with_nested_product_and_supplier(client: TestClient):
    customer = {
        "custID": 1,
        "custname": "Ada",
        "prod": [
            {
                "productID": 1,
                "prodname": "Book",
                "price": 12,
                "supp": {"supplierID": 1, "supplierName": "Press"},
            }
        ],
    }

    response = client.post("/invoice", json=customer)

    assert response.status_code == 200
    assert response.json() == customer
