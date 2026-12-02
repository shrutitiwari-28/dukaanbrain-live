"""Turns a *validated draft* into an atomic commit. Only called from /ai/confirm."""
import uuid

from app.schemas.transaction import TransactionInput
from app.services.seed import now_ist
from app.services.validator import validate


class ConfirmError(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


def confirm(inp: TransactionInput, store):
    d = validate(inp, store)
    if not d["can_confirm"]:
        raise ConfirmError(d["errors"] or ["Transaction is not valid."])
    deltas, new_items, lines = {}, [], []
    for ln in d["items"]:
        iid = ln["item_id"]
        if iid is None:  # new product from a purchase
            iid = "i_" + uuid.uuid4().hex[:8]
            new_items.append(dict(id=iid, name=ln["name"], unit=ln["unit"], stock=0, reorder_level=0,
                                  price=round(ln["unit_price"] * 1.15, 2), cost=ln["unit_price"], aliases=[]))
        sign = -1 if d["intent"] == "sale" else 1
        deltas[iid] = deltas.get(iid, 0) + sign * ln["quantity"]
        lines.append(dict(item_id=iid, name=ln["name"], quantity=ln["quantity"], unit=ln["unit"],
                          unit_price=ln["unit_price"], cost=ln["cost"], total=ln["total"]))
    cust = d["customer"]
    customer, balance_delta = None, 0.0
    if cust:
        cid = cust["id"] or "c_" + uuid.uuid4().hex[:8]
        customer = dict(id=cid, name=cust["name"], is_new=cust["is_new"])
        if d["intent"] == "sale":
            balance_delta = d["credit"]
        elif d["intent"] == "payment":
            balance_delta = -d["total"]
    txn = dict(id=uuid.uuid4().hex[:10], type=d["intent"], customer_id=customer["id"] if customer else None,
               customer_name=customer["name"] if customer else ("Walk-in" if d["intent"] == "sale" else None),
               items=lines, total=d["total"], paid=d["paid"], credit=d["credit"], payment_mode=d["payment_mode"],
               note=d["note"], category=d["category"], created_at=now_ist().isoformat())
    try:
        store.commit(txn, deltas, new_items, customer, balance_delta)
    except ValueError as exc:
        raise ConfirmError([str(exc)])
    return txn
