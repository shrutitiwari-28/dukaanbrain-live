"""Gemini integration. Gemini only interprets language/images into structured JSON or answers
questions from supplied records. All validation and arithmetic happen in validator.py.
Without GEMINI_API_KEY a small rule-based parser keeps the demo usable offline."""
import json
import re
import threading

from app.config import settings
from app.schemas.transaction import LineInput, TransactionInput
from app.services.matching import norm

EXTRACT_PROMPT = """You are the transaction parser for an Indian small-business assistant.
The owner speaks Hindi, Marathi, English or a mix. Convert the instruction into JSON ONLY:
{"intent":"sale|payment|purchase|expense|question|unknown",
 "customer_name":string|null,
 "items":[{"name":string,"quantity":number,"unit":string|null,"unit_price":number|null,"total":number|null}],
 "total_amount":number|null,"amount_paid":number|null,
 "payment_mode":"cash|upi|credit|partial","note":string|null,"category":string|null}
Rules: sale = shop sells to a customer; payment = customer repays Khata (jama/udhar chukta);
purchase = shop buys stock from a supplier; expense = rent, electricity, wages etc.
"on credit / udhar / khata / उधार" => payment_mode credit. Use the product names as spoken.
Never invent customers, items or amounts. Known products: %s. Known customers: %s."""

BILL_PROMPT = """Read this purchase bill/invoice image. Return JSON ONLY:
{"intent":"purchase","customer_name":null,"items":[{"name":string,"quantity":number,"unit":string|null,"unit_price":number|null,"total":number|null}],
"total_amount":number|null,"payment_mode":"cash","note":"supplier name if visible"}
Only include what is legible. Known products: %s."""

QA_PROMPT = """You are DukaanBrain, a virtual employee of a small shop. Answer the owner's question in the
language they used, briefly and in plain words, using ONLY the JSON records provided.
If the records do not contain the answer, say so. Do not predict or guess figures. Amounts are in rupees (₹)."""

_MODES = {"credit": "credit", "udhar": "credit", "khata": "credit", "partial": "partial", "upi": "upi",
          "online": "upi", "cash": "cash", "paid": "cash"}


_client_lock = threading.Lock()
_cached_client = None
_cached_api_key = None


def _client():
    """Return a shared, long-lived synchronous genai.Client (never closed during runtime).

    Keeping a module-level reference prevents Python from garbage-collecting a temporary
    genai.Client (whose __del__ closes the underlying httpx.Client) before
    models.generate_content() finishes executing.
    """
    global _cached_client, _cached_api_key
    key = settings.gemini_api_key
    if not key:
        return None
    if _cached_client is not None and _cached_api_key == key:
        return _cached_client
    with _client_lock:
        if _cached_client is None or _cached_api_key != key:
            from google import genai
            _cached_client = genai.Client(api_key=key)
            _cached_api_key = key
        return _cached_client


def _num(x):
    try:
        return None if x in (None, "") else float(x)
    except (TypeError, ValueError):
        return None


def to_input(raw: dict, transcript=None) -> TransactionInput:
    intent = raw.get("intent") if raw.get("intent") in ("sale", "payment", "purchase", "expense", "question") else "unknown"
    lines = []
    for it in raw.get("items") or []:
        if not it.get("name"):
            continue
        lines.append(LineInput(name=str(it["name"]), quantity=_num(it.get("quantity")) or 1, unit=it.get("unit"),
                               unit_price=_num(it.get("unit_price")), total=_num(it.get("total"))))
    return TransactionInput(intent=intent, customer_name=raw.get("customer_name"), items=lines,
                            total_amount=_num(raw.get("total_amount")), amount_paid=_num(raw.get("amount_paid")),
                            payment_mode=_MODES.get(str(raw.get("payment_mode", "cash")).lower(), "cash"),
                            note=raw.get("note"), category=raw.get("category"), transcript=transcript)


def _gen_json(client, model, parts, system):
    from google.genai import types
    resp = client.models.generate_content(
        model=model, contents=parts,
        config=types.GenerateContentConfig(system_instruction=system, response_mime_type="application/json",
                                           temperature=0))
    text = re.sub(r"^```(?:json)?|```$", "", (resp.text or "").strip(), flags=re.M).strip()
    return json.loads(text)


# ---------------------------------------------------------------- public API
def extract_transaction(transcript, language, items, customers) -> TransactionInput:
    client = _client()
    if client is None:
        return offline_extract(transcript, items, customers)
    system = EXTRACT_PROMPT % ([i["name"] for i in items], [c["name"] for c in customers])
    raw = _gen_json(client, settings.gemini_model, [f"Language hint: {language}\nInstruction: {transcript}"], system)
    return to_input(raw, transcript)


def scan_bill(image_bytes, mime, items) -> TransactionInput:
    client = _client()
    if client is None:
        raise RuntimeError("Bill scanning needs GEMINI_API_KEY in backend/.env")
    from google.genai import types
    parts = [types.Part.from_bytes(data=image_bytes, mime_type=mime), "Extract the bill."]
    raw = _gen_json(client, settings.gemini_model, parts, BILL_PROMPT % [i["name"] for i in items])
    raw["intent"] = "purchase"
    return to_input(raw, "Scanned bill")


def answer_question(question, context: dict) -> str:
    client = _client()
    if client is None:
        k = context["kpis"]
        return (f"(Gemini key not set, showing a summary.) This week sales ₹{k['sales_week']:g}, expenses "
                f"₹{k['expenses_week']:g}, estimated profit ₹{k['est_profit_week']:g}, outstanding Khata "
                f"₹{k['outstanding_credit']:g}, {k['low_stock_count']} items low on stock.")
    resp = client.models.generate_content(
        model=settings.gemini_qa_model,
        contents=[f"Records:\n{json.dumps(context, ensure_ascii=False, default=str)}\n\nQuestion: {question}"],
        config={"system_instruction": QA_PROMPT, "temperature": 0.2})
    return (resp.text or "").strip()


# ------------------------------------------------------------- offline parser
def offline_extract(text, items, customers) -> TransactionInput:
    t = norm(text)
    raw_l = text.lower()
    cust = next((c["name"] for c in customers if any(p and p in t for p in [norm(c["name"]), norm(c["name"]).split()[0]])), None)
    amounts = []
    for m in re.finditer(r"(?:₹|rs\.?\s*|rupees?\s*|रुपये\s*)(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:₹|rs\b|rupees?|रुपये)", raw_l.replace(",", "")):
        amounts.append(float(m.group(1) or m.group(2)))
    total = amounts[-1] if amounts else None
    mode = "credit" if re.search(r"credit|udhar|udhaar|khata|उधार|उधारी", raw_l) else "cash"
    if re.search(r"\?|how much|how many|kitna|kitne|kiska|कितना|कितने|who|which|what", raw_l):
        return TransactionInput(intent="question", transcript=text)
    if re.search(r"expense|kharcha|खर्च|electricity|rent|wages|salary|petrol|transport", raw_l):
        return TransactionInput(intent="expense", total_amount=total, note=text, category="General", transcript=text)
    if cust and re.search(r"paid back|repaid|returned|gave back|payment|jama|जमा|दिए|वापस|paid", raw_l) and not re.search(r"bought|kharida|खरीद", raw_l):
        return TransactionInput(intent="payment", customer_name=cust, total_amount=total, transcript=text)
    lines = []
    for it in items:
        for alias in [it["name"], *it.get("aliases", [])]:
            a = norm(alias)
            if a and re.search(rf"(?<!\w){re.escape(a)}(?!\w)", t):
                m = re.search(rf"(\d+(?:\.\d+)?)\s*(?:kg|kilo|litre|liter|l|packet|packets|piece|pcs|किलो|लीटर)?\s*{re.escape(a)}", t)
                m = m or re.search(rf"{re.escape(a)}\s*(\d+(?:\.\d+)?)\s*(?:kg|kilo|litre|liter|packet|packets|piece|pcs|किलो|लीटर)", t)
                lines.append(LineInput(name=it["name"], quantity=float(m.group(1)) if m else 1))
                break
    intent = "purchase" if re.search(r"purchased|restock|received|supplier|kharida stock|stock aaya", raw_l) else "sale"
    return TransactionInput(intent=intent, customer_name=cust, items=lines, total_amount=total,
                            payment_mode=mode if cust or mode == "cash" else "cash", transcript=text)
