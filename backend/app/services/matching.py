import re
from difflib import SequenceMatcher


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\u0900-\u097F ]+", " ", (s or "").lower())).strip()


def _score(a, b):
    if not a or not b:
        return 0
    if a == b:
        return 1.0
    if len(a) > 2 and (a in b.split() or b in a.split()):
        return 0.92
    return SequenceMatcher(None, a, b).ratio()


def match_item(name, items, threshold=0.74):
    q = norm(name)
    best, best_score = None, 0
    for it in items:
        for cand in [it["name"], *it.get("aliases", [])]:
            s = _score(q, norm(cand))
            if s > best_score:
                best, best_score = it, s
    return (best, best_score) if best_score >= threshold else (None, best_score)


def match_customer(name, customers, threshold=0.8):
    q = norm(name)
    best, best_score = None, 0
    for c in customers:
        full = norm(c["name"])
        s = max(_score(q, full), _score(q, full.split()[0]) * 0.95 if full else 0)
        if s > best_score:
            best, best_score = c, s
    return (best, best_score) if best_score >= threshold else (None, best_score)
