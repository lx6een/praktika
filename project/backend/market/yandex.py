import asyncio
import logging
from urllib.parse import quote

from playwright.sync_api import TimeoutError as PWTimeout

from .browser import open_page
from .utils import MAX_OFFERS, abs_link, price_from_text

log = logging.getLogger(__name__)


def fetch_yandex(query):
    q = query.strip()
    if not q:
        return []

    base = "https://market.yandex.ru"
    search_url = f"{base}/search?text={quote(q)}"
    found = []

    try:
        with open_page(20000) as page:
            try:
                page.goto(search_url, wait_until="domcontentloaded")
                page.wait_for_selector(
                    "[data-auto='SerpOrganicSnippet'], article, a[href*='/product--']",
                    timeout=20000,
                )
            except PWTimeout:
                pass

            blocks = page.query_selector_all("[data-auto='SerpOrganicSnippet']")
            if not blocks:
                blocks = page.query_selector_all("article")

            for block in blocks[:40]:
                a = block.query_selector("a[data-auto='snippet-link']")
                if not a:
                    a = block.query_selector("a[href*='/product--']")
                if not a:
                    continue

                href = a.get_attribute("href") or ""
                link = abs_link(base, href.split("?")[0])
                title = " ".join((a.inner_text() or "").split())

                price = None
                cur = block.query_selector("[data-auto='snippet-price-current']")
                if cur:
                    price = price_from_text(cur.inner_text() or "")

                if price is None:
                    for line in (block.inner_text() or "").splitlines():
                        if "₽" in line:
                            price = price_from_text(line)
                            if price:
                                break

                if title and price and link:
                    found.append(
                        {
                            "title": title,
                            "price": price,
                            "url": link,
                            "market": "Яндекс Маркет",
                        }
                    )
    except Exception:
        log.exception("yandex упал на %s", q)
        return []

    found.sort(key=lambda p: p["price"])
    return found[:MAX_OFFERS]


async def search_yandex(query):
    return await asyncio.to_thread(fetch_yandex, query)
