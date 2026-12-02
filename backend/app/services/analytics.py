"""Dashboard numbers and proactive alerts, computed strictly from recorded data."""
from datetime import datetime, timedelta

from app.services.seed import IST, now_ist


def _day(t):
    return datetime.fromisoformat(t["created_at"]).astimezone(IST).date()


def build_dashboard(store):
    today = now_ist().date()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    txns, items, customers = store.list_transactions(), store.list_items(), store.list_customers()
    sales = [t for t in txns if t["type"] == "sale"]
    expenses = [t for t in txns if t["type"] == "expense"]
    wk = set(days)
    sales_wk = [t for t in sales if _day(t) in wk]
    exp_wk = [t for t in expenses if _day(t) in wk]
    cogs = sum(l.get("cost", 0) * l["quantity"] for t in sales_wk for l in t["items"])
    trend = [dict(date=d.isoformat(), label=d.strftime("%a"),
                  sales=round(sum(t["total"] for t in sales_wk if _day(t) == d), 2),
                  expenses=round(sum(t["total"] for t in exp_wk if _day(t) == d), 2)) for d in days]
    low = [i for i in items if i["stock"] <= i["reorder_level"]]
    debtors = sorted((c for c in customers if c["balance"] > 0), key=lambda c: -c["balance"])
    kpis = dict(
        sales_today=trend[-1]["sales"], sales_week=round(sum(t["total"] for t in sales_wk), 2),
        expenses_week=round(sum(t["total"] for t in exp_wk), 2),
        est_profit_week=round(sum(t["total"] for t in sales_wk) - cogs - sum(t["total"] for t in exp_wk), 2),
        outstanding_credit=round(sum(c["balance"] for c in debtors), 2), credit_customers=len(debtors),
        low_stock_count=len(low), transactions_today=sum(1 for t in txns if _day(t) == today))
    sold = {}
    for t in sales_wk:
        for l in t["items"]:
            sold[l["item_id"]] = sold.get(l["item_id"], 0) + l["quantity"]
    insights = []
    for i in sorted(low, key=lambda i: i["stock"] - i["reorder_level"]):
        week_qty = sold.get(i["id"], 0)
        need = max(round(week_qty - i["stock"], 1), 0)
        tip = f" You sold {week_qty:g} {i['unit']} in the last 7 days; about {need:g} more would cover next week." if week_qty else ""
        insights.append(dict(kind="restock", severity="high" if i["stock"] <= i["reorder_level"] / 2 else "medium",
                             title=f"Restock {i['name']}",
                             detail=f"{i['stock']:g} {i['unit']} left (reorder level {i['reorder_level']:g}).{tip}"))
    for c in debtors[:3]:
        insights.append(dict(kind="khata", severity="medium", title=f"Follow up with {c['name']}",
                             detail=f"₹{c['balance']:g} is pending in Khata."))
    if sold:
        top = max(sold, key=sold.get)
        it = next(i for i in items if i["id"] == top)
        insights.append(dict(kind="trend", severity="info", title=f"{it['name']} is your top seller",
                             detail=f"{sold[top]:g} {it['unit']} sold in the last 7 days."))
    return dict(business=store.get_business(), kpis=kpis, trend=trend, low_stock=low, insights=insights,
                top_debtors=debtors[:5], recent_transactions=txns[:8], storage=store.kind)


def qa_context(store):
    d = build_dashboard(store)
    return dict(kpis=d["kpis"], trend=d["trend"], inventory=store.list_items(),
                customers=store.list_customers(), recent_transactions=store.list_transactions()[:60])
