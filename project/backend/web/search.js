const result = document.getElementById("result");
const queryInput = document.getElementById("query");
const btn = document.getElementById("btn");

function esc(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function httpLink(url) {
  if (!url) return "#";
  try {
    const u = new URL(url);
    if (u.protocol === "http:" || u.protocol === "https:") return u.href;
  } catch (_) {}
  return "#";
}

function show(html, err) {
  result.classList.remove("hidden");
  result.classList.toggle("error", !!err);
  result.innerHTML = html;
}

btn.addEventListener("click", async () => {
  const query = queryInput.value.trim();
  const markets = [];
  if (document.getElementById("m-ozon").checked) markets.push("ozon");
  if (document.getElementById("m-wb").checked) markets.push("wb");
  if (document.getElementById("m-ymarket").checked) markets.push("ymarket");

  if (!query) {
    show(
      '<div class="row"><div class="key">Ошибка</div><div class="val">' +
        esc("Введите название товара") +
        "</div></div>",
      true
    );
    queryInput.focus();
    return;
  }
  if (!markets.length) {
    show(
      '<div class="row"><div class="key">Ошибка</div><div class="val">Выберите маркетплейс</div></div>',
      true
    );
    return;
  }

  btn.disabled = true;
  show('<div class="row"><div class="key">Статус</div><div class="val">Ищем…</div></div>');

  try {
    const res = await fetch("/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, markets }),
    });

    let data = {};
    try {
      data = await res.json();
    } catch (e) {
      console.warn("битый json", e);
    }

    if (!res.ok) {
      show(
        '<div class="row"><div class="key">Ошибка</div><div class="val">' +
          esc(data.error || "Поиск не удался") +
          "</div></div>",
        true
      );
      return;
    }

    let price = data.price;
    if (typeof price === "number") price = price.toLocaleString("ru-RU");

    show(
      `<div class="row"><div class="key">Товар</div><div class="val">${esc(data.title)}</div></div>
       <div class="row"><div class="key">Маркет</div><div class="val">${esc(data.market)}</div></div>
       <div class="row"><div class="key">Цена</div><div class="val">${esc(price)} ₽</div></div>
       <div class="actions"><a class="link" href="${esc(httpLink(data.url))}" target="_blank" rel="noopener noreferrer">Открыть на сайте</a></div>`
    );
  } catch (e) {
    console.warn(e);
    show(
      '<div class="row"><div class="key">Ошибка</div><div class="val">' +
        esc("Сервер не отвечает — проверьте что uvicorn запущен") +
        "</div></div>",
      true
    );
  } finally {
    btn.disabled = false;
  }
});

queryInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") btn.click();
});
