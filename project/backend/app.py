import asyncio
import logging
import sys
from typing import Literal

# uvicorn на винде иногда поднимает loop без subprocess
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from market.ozon import search_ozon
from market.utils import pick_cheapest
from market.wb import search_wb
from market.yandex import search_yandex

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("api")

WEB = "web"
ALL_MARKETS = ("ozon", "wb", "ymarket")

MARKETS = {
    "ozon": search_ozon,
    "wb": search_wb,
    "ymarket": search_yandex,
}

app = FastAPI()
app.mount("/web", StaticFiles(directory=WEB), name="web")


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=200)
    markets: list[Literal["ozon", "wb", "ymarket"]] = Field(default_factory=list)


@app.get("/")
def index():
    return FileResponse(f"{WEB}/index.html")


@app.post("/search")
async def search(req: SearchRequest):
    query = req.query.strip()
    names = req.markets or list(ALL_MARKETS)

    jobs = [(name, MARKETS[name]) for name in names]

    log.info("ищем %r в %s", query, [n for n, _ in jobs])
    raw = await asyncio.gather(
        *[fn(query) for _, fn in jobs],
        return_exceptions=True,
    )

    items = []
    for (name, _), part in zip(jobs, raw):
        if isinstance(part, Exception):
            log.warning("%s отвалился: %s", name, part)
            continue
        items.extend(part)

    best = pick_cheapest(items)
    if not best:
        return JSONResponse({"error": "Товар не найден"}, status_code=404)

    return {
        "title": best["title"],
        "market": best["market"],
        "price": best["price"],
        "url": best["url"],
    }
