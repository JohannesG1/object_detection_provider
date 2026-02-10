from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)

def test_read_index():
    response = client.get("/")
    assert response.status_code == 200

def test_read_docs():
    response = client.get("/docs")
    assert response.status_code == 200

def test_read_models():
    response = client.get("/models")
    assert response.status_code == 200

def test_read_important_models():
     response = client.get("/models/facebook%252Fdetr-resnet-50")
     assert response.status_code == 200
     response = client.get("/models/hustvl%252Fyolos-tiny")
     assert response.status_code == 200


# todo testing

# caching layer

# versioning