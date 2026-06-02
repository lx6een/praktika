import asyncio
import logging
from urllib.parse import quote

from playwright.sync_api import TimeoutError as PWTimeout

from .browser import open_page
from .utils import MAX_OFFERS, abs_link, price_from_text

log = logging.getLogger(__name__)


def wb_search(query):
    q = query.strip()
    if not q:
        return []

    base = "https://www.wildberries.ru"
    url = f"{base}/catalog/0/search.aspx?search={quote(q)}"
    items = []

    try:
        with open_page(25000) as page:
            try:
                page.goto(url, wait_until="domcontentloaded")
                # wb часто долго крутит если антибот сработал
                page.wait_for_selector("article.product-card, .product-card", timeout=25000)
            except PWTimeout:
                pass

            for card in page.query_selector_all("article.product-card, .product-card")[:40]:
                link_el = card.query_selector("a.product-card__link, a[href*='/catalog/']")
                if not link_el:
                    continue

                href = link_el.get_attribute("href") or ""
                product_url = abs_link(base, href.split("?")[0])

                title = card.get_attribute("aria-label")
                if not title:
                    title = link_el.get_attribute("aria-label")
                if not title:
                    title = link_el.inner_text()
                title = " ".join((title or "").split())

                price_raw = ""
                for sel in (".price__lower-price", ".price__current", "[class*='price']"):
                    el = card.query_selector(sel)
                    if el:
                        price_raw = el.inner_text() or ""
                        if price_raw.strip():
                            break

                price = price_from_text(price_raw)
                if not (title and price and product_url):
                    continue

                items.append(
                    {
                        "title": title,
                        "price": price,
                        "url": product_url,
                        "market": "Wildberries",
                    }
                )
    except Exception:
        log.exception("wb упал на %s", q)
        return []

    items.sort(key=lambda x: x["price"])
    return items[:MAX_OFFERS]


async def search_wb(query):
    return await asyncio.to_thread(wb_search, query)
