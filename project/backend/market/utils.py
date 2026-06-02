import re
from urllib.parse import urljoin

MAX_OFFERS = 20

_price_digits = re.compile(r"(\d[\d\s\u00A0]*)")


def price_from_text(s):
    if not s:
        return None
    m = _price_digits.search(s)
    if not m:
        return None
    num = re.sub(r"[\s\u00A0]", "", m.group(1))
    try:
        return int(num)
    except ValueError:
        return None


def abs_link(base, href):
    if not href:
        return base
    return urljoin(base, href)


def pick_cheapest(items):
    with_price = [
        p for p in items if isinstance(p.get("price"), int) and p["price"] > 0
    ]
    if not with_price:
        return None
    return min(with_price, key=lambda p: p["price"])
