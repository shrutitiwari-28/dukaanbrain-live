"""Realistic kirana demo data used when the store is empty."""
import random
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist():
    return datetime.now(IST)


ITEMS = [
    ("rice", "Basmati Rice", "kg", 42, 15, 60, 48, ["rice", "chawal", "chaval", "basmati", "tandul", "तांदूळ", "चावल"]),
    ("dal", "Toor Dal", "kg", 18, 10, 150, 128, ["dal", "daal", "toor", "तूर", "दाल"]),
    ("sugar", "Sugar", "kg", 30, 12, 46, 41, ["sugar", "shakkar", "cheeni", "साखर", "चीनी", "शक्कर"]),
    ("milk", "Amul Milk", "litre", 24, 10, 56, 52, ["milk", "doodh", "dudh", "दूध"]),
    ("atta", "Wheat Atta", "kg", 55, 20, 42, 36, ["atta", "flour", "आटा", "पीठ"]),
    ("oil", "Sunflower Oil", "litre", 9, 10, 150, 132, ["oil", "tel", "तेल"]),
    ("tea", "Tea Powder", "packet", 14, 6, 110, 96, ["tea", "chai", "चाय"]),
    ("parle", "Parle-G", "packet", 80, 30, 10, 8.5, ["parle", "parle-g", "biscuit", "बिस्कीट"]),
    ("salt", "Salt", "packet", 3, 10, 28, 24, ["salt", "namak", "नमक", "मीठ"]),
    ("maggi", "Maggi Noodles", "packet", 40, 20, 14, 12, ["maggi", "noodles", "मैगी"]),
]
CUSTOMERS = [("c_ramesh", "Ramesh Patil", "9822000001", 340), ("c_sunita", "Sunita Devi", "9822000002", 1250),
             ("c_anil", "Anil Kulkarni", "9822000003", 0), ("c_meena", "Meena Joshi", "9822000004", 560),
             ("c_farid", "Farid Shaikh", "9822000005", 90)]


def build_seed():
    items = [dict(id=i, name=n, unit=u, stock=s, reorder_level=r, price=p, cost=c, aliases=a)
             for i, n, u, s, r, p, c, a in ITEMS]
    customers = [dict(id=i, name=n, phone=p, balance=b) for i, n, p, b in CUSTOMERS]
    rnd = random.Random(7)
    txns, counter = [], 0
    for days_ago in range(6, -1, -1):
        for _ in range(rnd.randint(3 if days_ago else 2, 5 if days_ago else 3)):
            it = rnd.choice(items)
            qty = rnd.choice([1, 2, 3, 5]) if it["unit"] != "packet" else rnd.choice([2, 5, 10])
            total = round(qty * it["price"], 2)
            when = now_ist().replace(hour=rnd.randint(8, 19), minute=rnd.randint(0, 59)) - timedelta(days=days_ago)
            if when > now_ist():
                when = now_ist() - timedelta(minutes=rnd.randint(5, 90))
            counter += 1
            txns.append(dict(id=f"seed{counter}", type="sale", customer_id=None, customer_name="Walk-in",
                             items=[dict(item_id=it["id"], name=it["name"], quantity=qty, unit=it["unit"],
                                         unit_price=it["price"], cost=it["cost"], total=total)],
                             total=total, paid=total, credit=0, payment_mode="cash", note="", category="",
                             created_at=when.isoformat()))
        if days_ago in (6, 3, 0):
            counter += 1
            amt = rnd.choice([450, 800, 1200])
            when = now_ist().replace(hour=9, minute=15) - timedelta(days=days_ago)
            if when > now_ist():
                when = now_ist() - timedelta(minutes=30)
            txns.append(dict(id=f"seed{counter}", type="expense", customer_id=None, customer_name=None, items=[],
                             total=amt, paid=amt, credit=0, payment_mode="cash", note="Shop expense",
                             category=rnd.choice(["Electricity", "Transport", "Helper wages"]),
                             created_at=when.isoformat()))
    return dict(business=dict(name="Sharma Kirana & General Store", business_type="kirana", owner="Mr. Sharma"),
                items=items, customers=customers, transactions=txns)
