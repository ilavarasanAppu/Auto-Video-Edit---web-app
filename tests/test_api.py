import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_root_endpoint():
    res = client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data["app"] == "Antigravity"
    assert data["status"] == "online"

def test_system_status_endpoint():
    res = client.get("/api/v1/system/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "libraries" in data["data"]
    assert "models" in data["data"]

def test_plugins_list():
    res = client.get("/api/v1/plugins")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert len(data["plugins"]) >= 3

def test_project_crud():
    # Create
    create_res = client.post("/api/v1/projects", json={"name": "Test Suite Project"})
    assert create_res.status_code == 200
    project = create_res.json()["project"]
    proj_id = project["id"]

    # Read
    get_res = client.get(f"/api/v1/projects/{proj_id}")
    assert get_res.status_code == 200
    assert get_res.json()["project"]["name"] == "Test Suite Project"

    # Delete
    del_res = client.delete(f"/api/v1/projects/{proj_id}")
    assert del_res.status_code == 200
