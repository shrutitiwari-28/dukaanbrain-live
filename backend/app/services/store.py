"""Persistence. FirestoreStore (production) and LocalJsonStore (zero-setup demo fallback).
Both expose the same interface; `commit` applies a confirmed transaction atomically."""
import json
import os
import threading
from functools import lru_cache

from app.config import settings
from app.services.seed import build_seed


def _check_commit(items, stock_deltas, customer, balance_delta):
    for iid, delta in stock_deltas.items():
        it = items.get(iid)
        if it is None:
            raise ValueError(f"Unknown item {iid}")
        if it["stock"] + delta < -1e-9:
            raise ValueError(f"Not enough stock for {it['name']} (have {it['stock']:g})")
    if customer and not customer.get("is_new") and balance_delta < 0:
        pass  # repayments above balance are rejected by the validator before commit


class LocalJsonStore:
    kind = "local-json"

    def __init__(self, path):
        self.path = path
        self._lock = threading.RLock()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self._data = json.load(f)
        else:
            self._data = build_seed()
            self._save()

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=1)

    def get_business(self):
        return dict(self._data["business"])

    def set_business(self, patch):
        with self._lock:
            self._data["business"].update({k: v for k, v in patch.items() if v})
            self._save()
            return self.get_business()

    def list_items(self):
        return [dict(i) for i in self._data["items"]]

    def list_customers(self):
        return [dict(c) for c in self._data["customers"]]

    def list_transactions(self):
        return sorted((dict(t) for t in self._data["transactions"]), key=lambda t: t["created_at"], reverse=True)

    def upsert_item(self, item):
        with self._lock:
            for i, existing in enumerate(self._data["items"]):
                if existing["id"] == item["id"]:
                    self._data["items"][i] = item
                    break
            else:
                self._data["items"].append(item)
            self._save()
            return item

    def upsert_customer(self, cust):
        with self._lock:
            for i, existing in enumerate(self._data["customers"]):
                if existing["id"] == cust["id"]:
                    self._data["customers"][i] = {**existing, **cust}
                    break
            else:
                self._data["customers"].append(cust)
            self._save()
            return cust

    def commit(self, txn, stock_deltas, new_items, customer, balance_delta):
        with self._lock:
            items = {i["id"]: i for i in self._data["items"]}
            for ni in new_items:
                items[ni["id"]] = dict(ni)
            _check_commit(items, stock_deltas, customer, balance_delta)
            for ni in new_items:
                self._data["items"].append(items[ni["id"]])
            for iid, delta in stock_deltas.items():
                items[iid]["stock"] = round(items[iid]["stock"] + delta, 3)
            if customer:
                found = next((c for c in self._data["customers"] if c["id"] == customer["id"]), None)
                if found is None:
                    found = dict(id=customer["id"], name=customer["name"], phone="", balance=0)
                    self._data["customers"].append(found)
                found["balance"] = round(found["balance"] + balance_delta, 2)
            self._data["transactions"].append(txn)
            self._save()
            return txn


class FirestoreStore:
    kind = "firestore"

    def __init__(self, credentials_path, shop_id):
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(credentials_path))
        self._fs = firestore
        self.db = firestore.client()
        self.shop = self.db.collection("shops").document(shop_id)
        if not self.shop.get().exists:
            seed = build_seed()
            self.shop.set(seed["business"])
            for key, coll in (("items", "items"), ("customers", "customers"), ("transactions", "transactions")):
                for doc in seed[key]:
                    self.shop.collection(coll).document(doc["id"]).set(doc)

    def _list(self, coll):
        return [d.to_dict() for d in self.shop.collection(coll).stream()]

    def get_business(self):
        return self.shop.get().to_dict()

    def set_business(self, patch):
        self.shop.set({k: v for k, v in patch.items() if v}, merge=True)
        return self.get_business()

    def list_items(self):
        return self._list("items")

    def list_customers(self):
        return self._list("customers")

    def list_transactions(self):
        return sorted(self._list("transactions"), key=lambda t: t["created_at"], reverse=True)

    def upsert_item(self, item):
        self.shop.collection("items").document(item["id"]).set(item)
        return item

    def upsert_customer(self, cust):
        self.shop.collection("customers").document(cust["id"]).set(cust, merge=True)
        return cust

    def commit(self, txn, stock_deltas, new_items, customer, balance_delta):
        new_by_id = {i["id"]: i for i in new_items}
        tx = self.db.transaction()
        shop = self.shop

        @self._fs.transactional
        def run(t):
            # All reads first (Firestore requirement)
            snaps = {}
            for iid in stock_deltas:
                snaps[iid] = new_by_id[iid] if iid in new_by_id else shop.collection("items").document(iid).get(transaction=t).to_dict()
            csnap = None
            if customer:
                csnap = shop.collection("customers").document(customer["id"]).get(transaction=t)
            items = {k: dict(v) for k, v in snaps.items() if v}
            _check_commit(items, stock_deltas, customer, balance_delta)
            for iid, delta in stock_deltas.items():
                it = items[iid]
                it["stock"] = round(it["stock"] + delta, 3)
                t.set(shop.collection("items").document(iid), it)
            if customer:
                cur = csnap.to_dict() if csnap.exists else dict(id=customer["id"], name=customer["name"], phone="", balance=0)
                cur["balance"] = round(cur["balance"] + balance_delta, 2)
                t.set(shop.collection("customers").document(customer["id"]), cur)
            t.set(shop.collection("transactions").document(txn["id"]), txn)

        run(tx)
        return txn


@lru_cache(maxsize=1)
def get_store():
    if settings.firebase_credentials and os.path.exists(settings.firebase_credentials):
        try:
            return FirestoreStore(settings.firebase_credentials, settings.shop_id)
        except Exception as exc:  # fall back so the demo never dies on credentials
            print(f"[store] Firestore unavailable ({exc}); using local JSON store")
    return LocalJsonStore(settings.data_path)
