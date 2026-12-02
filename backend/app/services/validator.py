"""Deterministic validation + calculation. Gemini only *interprets*; this module decides
what is valid and computes every number. It never writes to the store."""
from app.schemas.transaction import TransactionInput
from app.services.matching import match_customer, match_item


def _r(x):
    return round(float(x), 2)


def validate(inp: TransactionInput, store) -> dict:
    items, customers = store.list_items(), store.list_customers()
    warnings, errors = [], []
    draft = dict(intent=inp.intent, customer=None, items=[], total=0.0, paid=0.0, credit=0.0,
                 payment_mode=inp.payment_mode, note=inp.note or "", category=inp.category or "",
                 transcript=inp.transcript, warnings=warnings, errors=errors, can_confirm=False)

    if inp.intent not in ("sale", "payment", "purchase", "expense"):
        errors.append("I could not understand this as a sale, payment, purchase or expense.")
        return draft

    # ---- customer
    cust, name = None, (inp.customer_name or "").strip()
    if inp.customer_id:
        cust = next((c for c in customers if c["id"] == inp.customer_id), None)
    if cust is None and name:
        cust, _ = match_customer(name, customers)
    if cust:
        draft["customer"] = dict(id=cust["id"], name=cust["name"], balance=cust["balance"], is_new=False)
    elif name:
        draft["customer"] = dict(id=None, name=name, balance=0, is_new=True)

    # ---- expense
    if inp.intent == "expense":
        amt = inp.total_amount or 0
        if amt <= 0:
            errors.append("Enter the expense amount.")
        draft.update(total=_r(amt), paid=_r(amt), category=draft["category"] or "General")
        draft["can_confirm"] = not errors
        return draft

    # ---- repayment
    if inp.intent == "payment":
        amt = inp.total_amount or inp.amount_paid or 0
        if not cust:
            errors.append("Pick an existing Khata customer for a repayment.")
        elif amt <= 0:
            errors.append("Enter the amount received.")
        elif amt > cust["balance"] + 1e-9:
            errors.append(f"{cust['name']} only owes ₹{cust['balance']:g}.")
        draft.update(total=_r(amt), paid=_r(amt), payment_mode=inp.payment_mode if inp.payment_mode != "credit" else "cash")
        draft["can_confirm"] = not errors
        return draft

    # ---- sale / purchase
    if not inp.items:
        errors.append("No items found.")
    lines, wanted = [], {}
    single_total = inp.total_amount if len(inp.items) == 1 else None
    for ln in inp.items:
        qty = float(ln.quantity or 0)
        item = next((i for i in items if i["id"] == ln.item_id), None) if ln.item_id else None
        if item is None and ln.name:
            item, _ = match_item(ln.name, items)
        if qty <= 0:
            errors.append(f"Quantity for “{ln.name}” must be more than 0.")
            continue
        if ln.unit_price is not None:
            price = ln.unit_price
        elif ln.total is not None:
            price = ln.total / qty
        elif single_total:
            price = single_total / qty
        else:
            price = item["price"] if item else 0
        row = dict(item_id=item["id"] if item else None, name=item["name"] if item else ln.name,
                   matched=bool(item), is_new=False, quantity=qty, unit=ln.unit or (item["unit"] if item else "piece"),
                   unit_price=_r(price), total=_r(price * qty), cost=item["cost"] if item else _r(price),
                   stock_available=item["stock"] if item else None)
        if inp.intent == "sale":
            if not item:
                errors.append(f"“{ln.name}” is not in your inventory. Pick a product or add it first.")
            else:
                wanted[item["id"]] = wanted.get(item["id"], 0) + qty
                if price <= 0:
                    errors.append(f"Set a price for {item['name']}.")
        else:  # purchase
            if not item:
                row["is_new"] = True
                warnings.append(f"“{ln.name}” will be added as a new product.")
            if price <= 0:
                errors.append(f"Set the buying price for {row['name']}.")
        lines.append(row)
    if inp.intent == "sale":
        for iid, q in wanted.items():
            it = next(i for i in items if i["id"] == iid)
            if q > it["stock"] + 1e-9:
                errors.append(f"Only {it['stock']:g} {it['unit']} of {it['name']} in stock (asked {q:g}).")
            elif it["stock"] - q < it["reorder_level"]:
                warnings.append(f"{it['name']} will fall below its reorder level.")

    total = _r(sum(l["total"] for l in lines))
    paid, credit, mode = total, 0.0, inp.payment_mode
    if inp.intent == "sale":
        if mode in ("credit", "partial") and not draft["customer"]:
            errors.append("Credit sales need a customer name.")
        if mode == "credit":
            paid, credit = 0.0, total
        elif mode == "partial":
            paid = _r(inp.amount_paid or 0)
            if not 0 < paid < total:
                errors.append("For part payment, amount paid must be between 0 and the total.")
            credit = _r(total - paid)
        if draft["customer"] and draft["customer"]["is_new"]:
            warnings.append(f"“{draft['customer']['name']}” is a new customer and will be added to Khata.")
    elif mode in ("credit", "partial"):
        draft["payment_mode"] = "cash"

    draft.update(items=lines, total=total, paid=paid, credit=credit)
    draft["can_confirm"] = not errors and bool(lines)
    return draft
