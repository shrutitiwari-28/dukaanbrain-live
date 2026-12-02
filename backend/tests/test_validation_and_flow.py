import os
import tempfile

os.environ["GEMINI_API_KEY"] = ""
os.environ["DUKAAN_DATA_PATH"] = os.path.join(tempfile.mkdtemp(), "store.json")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def item(iid):
    return next(i for i in client.get("/inventory").json() if i["id"] == iid)


def cust(cid):
    return client.get(f"/khata/{cid}").json()["customer"]


def test_routes_and_dashboard():
    assert client.get("/health").json()["status"] == "ok"
    d = client.get("/dashboard").json()
    assert d["kpis"]["outstanding_credit"] == 2240 and d["kpis"]["low_stock_count"] >= 2
    assert len(d["trend"]) == 7


def test_interpret_does_not_mutate_then_confirm_updates():
    stock, bal = item("rice")["stock"], cust("c_ramesh")["balance"]
    draft = client.post("/ai/interpret", json={"transcript": "Ramesh bought 2 kg rice for ₹120 on credit"}).json()
    assert draft["can_confirm"] and draft["total"] == 120 and draft["credit"] == 120
    assert item("rice")["stock"] == stock and cust("c_ramesh")["balance"] == bal  # unconfirmed => untouched
    r = client.post("/ai/confirm", json={"intent": "sale", "customer_id": "c_ramesh",
                                         "items": [{"item_id": "rice", "name": "rice", "quantity": 2, "unit_price": 60}],
                                         "payment_mode": "credit"})
    assert r.status_code == 200
    assert item("rice")["stock"] == stock - 2 and cust("c_ramesh")["balance"] == bal + 120


def test_insufficient_stock_rejected():
    r = client.post("/ai/confirm", json={"intent": "sale", "items": [{"name": "salt", "quantity": 99}]})
    assert r.status_code == 422 and "stock" in r.json()["detail"][0]


def test_khata_repayment_and_overpayment():
    bal = cust("c_sunita")["balance"]
    ok = client.post("/ai/confirm", json={"intent": "payment", "customer_name": "Sunita", "total_amount": 250})
    assert ok.status_code == 200 and cust("c_sunita")["balance"] == bal - 250
    assert client.post("/ai/confirm", json={"intent": "payment", "customer_name": "Sunita", "total_amount": 99999}).status_code == 422


def test_hindi_alias_matching():
    d = client.post("/ai/interpret", json={"transcript": "Meena ne 3 kg chawal liya"}).json()
    assert d["items"][0]["item_id"] == "rice" and d["customer"]["id"] == "c_meena"
