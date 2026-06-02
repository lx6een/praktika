import asyncio
import logging
from urllib.parse import quote

from playwright.sync_api import TimeoutError as PWTimeout

from .browser import open_page
from .utils import MAX_OFFERS, abs_link, price_from_text

log = logging.getLogger(__name__)


def grab_ozon(query):
    q = query.strip()
    if not q:
        return []

    base = "https://www.ozon.ru"
    url = f"{base}/search/?text={quote(q)}"
    out = []

    try:
        with open_page(20000) as page:
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_selector("a[href*='/product/']", timeout=20000)
            except PWTimeout:
                pass

            seen = set()
            for a in page.query_selector_all("a[href*='/product/']")[:80]:
                href = a.get_attribute("href")
                if not href:
                    continue

                link = abs_link(base, href.split("?")[0])
                if link in seen:
                    continue
                seen.add(link)

                title = " ".join((a.inner_text() or "").split())
                price = None
                try:
                    card = a.evaluate_handle("el => el.closest('div')")
                    if card:
                        text = card.evaluate("el => el.innerText") or ""
                        for line in text.splitlines():
                            if "₽" in line:
                                price = price_from_text(line)
                                if price:
                                    break
                except Exception:
                    pass

                if title and price:
                    out.append({"title": title, "price": price, "url": link, "market": "Ozon"})
    except Exception:
        log.exception("ozon упал на %s", q)
        return []

    out.sort(key=lambda x: x["price"])
    return out[:MAX_OFFERS]


async def search_ozon(query):
    return await asyncio.to_thread(grab_ozon, query)
