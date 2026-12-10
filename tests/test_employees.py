import pytest
from fastapi.testclient import TestClient

from main import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


def valid_employee(**overrides):
    data = {
        "name": "Jane Doe",
        "email": "jane.doe@example.com",
        "department": "Engineering",
        "position": "Software Engineer",
        "salary": 75000.0,
        "hire_date": "2026-01-15",
    }
    data.update(overrides)
    return data


def test_create_employee(client):
    response = client.post("/employees", json=valid_employee())
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Jane Doe"
    assert body["email"] == "jane.doe@example.com"


def test_list_employees(client):
    client.post("/employees", json=valid_employee())
    client.post("/employees", json=valid_employee(name="John Smith"))

    response = client.get("/employees")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_employee(client):
    created = client.post("/employees", json=valid_employee()).json()

    response = client.get(f"/employees/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Jane Doe"


def test_get_employee_not_found(client):
    response = client.get("/employees/999")
    assert response.status_code == 404


def test_replace_employee(client):
    created = client.post("/employees", json=valid_employee()).json()

    response = client.put(
        f"/employees/{created['id']}",
        json=valid_employee(name="Jane Updated", salary=90000.0),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["name"] == "Jane Updated"
    assert body["salary"] == 90000.0


def test_replace_employee_not_found(client):
    response = client.put("/employees/999", json=valid_employee())
    assert response.status_code == 404


def test_update_employee_partial(client):
    created = client.post("/employees", json=valid_employee()).json()

    response = client.patch(
        f"/employees/{created['id']}", json={"position": "Senior Engineer"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["position"] == "Senior Engineer"
    assert body["name"] == "Jane Doe"


def test_update_employee_not_found(client):
    response = client.patch("/employees/999", json={"name": "Nobody"})
    assert response.status_code == 404


def test_delete_employee(client):
    created = client.post("/employees", json=valid_employee()).json()

    response = client.delete(f"/employees/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/employees/{created['id']}").status_code == 404


def test_delete_employee_not_found(client):
    response = client.delete("/employees/999")
    assert response.status_code == 404


def test_create_employee_invalid_email(client):
    response = client.post("/employees", json=valid_employee(email="not-an-email"))
    assert response.status_code == 422


def test_create_employee_invalid_salary(client):
    response = client.post("/employees", json=valid_employee(salary=-100))
    assert response.status_code == 422


def test_create_employee_missing_fields(client):
    response = client.post("/employees", json={"name": "Jane Doe"})
    assert response.status_code == 422


def test_openapi_docs_available(client):
    assert client.get("/docs").status_code == 200
    schema = client.get("/openapi.json")
    assert schema.status_code == 200
    assert schema.json()["info"]["title"] == "Employee Management API"
