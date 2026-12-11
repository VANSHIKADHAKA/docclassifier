import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["DATABASE_URL"] = "sqlite:///test.db"
import pytest
from fastapi.testclient import TestClient
from main import app, Base, engine
from train import sample, image_of

c = TestClient(app)

@pytest.fixture
def auth():
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    body = {"email": "a@b.com", "password": "password123"}
    assert c.post("/auth/register", json=body).status_code == 201
    token = c.post("/auth/login", data={"username": body["email"], "password": body["password"]}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_public():
    assert c.get("/health").json()["status"] == "ok"
    assert c.get("/model-info").status_code == 200
    assert c.get("/documents").status_code == 401

@pytest.mark.parametrize("label", ["Aadhaar", "PAN", "Marksheet"])
def test_flow(auth, label):
    random.seed(1)
    up = c.post("/upload", headers=auth, files={"file": ("a.png", image_of(sample(label)), "image/png")})
    url = f"/documents/{up.json()['id']}"
    res = c.post(f"/predict/{up.json()['id']}", headers=auth).json()
    assert res["label"] == label and 0.5 <= res["confidence"] <= 1
    assert c.patch(url, headers=auth, json={"label": "Unknown"}).json()["label"] == "Unknown"
    assert c.delete(url, headers=auth).status_code == 204
    assert c.get(url, headers=auth).status_code == 404

def test_bad_type(auth):
    assert c.post("/upload", headers=auth, files={"file": ("a.txt", b"hi")}).status_code == 415
