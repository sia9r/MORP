from fastapi.testclient import TestClient
from metaheuristic_lab.api import app
client=TestClient(app)

def test_health():
    r=client.get("/api/v1/health"); assert r.status_code==200 and r.json()["status"]=="ok"

def test_benchmarks():
    r=client.get("/api/v1/benchmarks?dimension=10"); assert r.status_code==200 and len(r.json())==5
