"""Deterministic local e-commerce fixture. No external services or credentials."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

PRODUCTS = (
    {"id": "phone", "name": "Nova Phone", "category": "phones", "price": 12000},
    {"id": "tablet", "name": "Orbit Tablet", "category": "tablets", "price": 18000},
    {"id": "case", "name": "Phone Case", "category": "accessories", "price": 500},
    {"id": "charger", "name": "USB Charger", "category": "accessories", "price": 900},
)
CATALOG = {p["id"]: p for p in PRODUCTS}
HTML = """&lt;!doctype html&gt;
&lt;html lang="en"&gt;&lt;head&gt;&lt;meta charset="utf-8"&gt;&lt;title&gt;QA Demo Shop&lt;/title&gt;
&lt;style&gt;body{font:16px system-ui;max-width:900px;margin:32px auto;padding:16px;color:#172b45}button,input,select{font:inherit;padding:8px}article{border:1px solid #ccd6e0;padding:12px;margin:10px 0}#error{color:#a00}button{cursor:pointer}&lt;/style&gt;
&lt;/head&gt;&lt;body&gt;&lt;h1&gt;QA Demo Shop&lt;/h1&gt;
&lt;p&gt;Local test fixture — no accounts, payments or real orders.&lt;/p&gt;
&lt;form id="search-form"&gt;&lt;label for="search"&gt;Search&lt;/label&gt;&lt;input id="search"&gt;
&lt;button type="submit"&gt;Search&lt;/button&gt;&lt;/form&gt;
&lt;label for="category"&gt;Category&lt;/label&gt;&lt;select id="category"&gt;
&lt;option value="all"&gt;All&lt;/option&gt;&lt;option value="phones"&gt;Phones&lt;/option&gt;
&lt;option value="tablets"&gt;Tablets&lt;/option&gt;&lt;option value="accessories"&gt;Accessories&lt;/option&gt;&lt;/select&gt;
&lt;label for="sort"&gt;Sort&lt;/label&gt;&lt;select id="sort"&gt;&lt;option value="default"&gt;Default&lt;/option&gt;
&lt;option value="price_asc"&gt;Price low to high&lt;/option&gt;&lt;option value="price_desc"&gt;Price high to low&lt;/option&gt;&lt;/select&gt;
&lt;p id="error" role="alert"&gt;&lt;/p&gt;&lt;p id="results" aria-live="polite" aria-busy="true"&gt;&lt;/p&gt;
&lt;section id="products" aria-label="Products"&gt;&lt;/section&gt;
&lt;h2&gt;Cart&lt;/h2&gt;&lt;p&gt;Items: &lt;span id="cart-count"&gt;0&lt;/span&gt; | Total: INR &lt;span id="cart-total"&gt;0&lt;/span&gt;&lt;/p&gt;
&lt;section id="cart" aria-label="Cart"&gt;&lt;/section&gt;
&lt;script&gt;
const el = id =&gt; document.getElementById(id);
let cart = {}, queryVersion = 0, cartVersion = 0;
function node(tag, text) { const n = document.createElement(tag); n.textContent = text; return n; }
async function refreshProducts() {
  const version = ++queryVersion;
  const q = el("search").value, category = el("category").value, sort = el("sort").value;
  const results = el("results");
  results.setAttribute("aria-busy", "true");
  try {
    const params = new URLSearchParams({q, category, sort});
    const response = await fetch("/api/products?" + params);
    if (!response.ok) throw Error("Catalog request failed");
    const payload = await response.json();
    if (version !== queryVersion) return;
    el("products").replaceChildren();
    for (const p of payload.products) {
      const card = node("article", "");
      card.className = "product-card"; card.dataset.id = p.id;
      card.append(node("h3", p.name));
      const price = node("p", "INR " + p.price); price.className = "product-price"; price.dataset.price = p.price;
      const button = node("button", "Add to cart"); button.dataset.add = p.id;
      button.onclick = () =&gt; { cart[p.id] = (cart[p.id] || 0) + 1; refreshCart(); };
      card.append(price, button); el("products").append(card);
    }
    results.textContent = payload.products.length + " product(s)";
    results.dataset.query = q; results.dataset.category = category; results.dataset.sort = sort;
    el("error").textContent = "";
  } catch(e) { if (version === queryVersion) el("error").textContent = e.message; }
  finally { if (version === queryVersion) results.setAttribute("aria-busy", "false"); }
}
async function refreshCart() {
  const version = ++cartVersion;
  const items = Object.entries(cart).map(([id, quantity]) =&gt; ({id, quantity}));
  try {
    const response = await fetch("/api/cart/quote", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({items})});
    if (!response.ok) throw Error("Cart request failed");
    const quote = await response.json();
    if (version !== cartVersion) return;
    el("cart-count").textContent = quote.count; el("cart-total").textContent = quote.total;
    el("cart").replaceChildren();
    for (const item of quote.items) {
      const row = node("p", item.name + " x " + item.quantity + " ");
      const button = node("button", "Remove"); button.dataset.remove = item.id;
      button.onclick = () =&gt; { delete cart[item.id]; refreshCart(); };
      row.append(button); el("cart").append(row);
    }
    el("error").textContent = "";
  } catch(e) { if (version === cartVersion) el("error").textContent = e.message; }
}
el("search-form").onsubmit = e =&gt; {e.preventDefault(); refreshProducts();};
el("category").onchange = refreshProducts; el("sort").onchange = refreshProducts;
refreshProducts();
&lt;/script&gt;&lt;/body&gt;&lt;/html&gt;"""


class ShopHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, status, payload, content_type="application/json; charset=utf-8"):
        data = (json.dumps(payload) if content_type.startswith("application/json") else payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            return self.respond(200, HTML, "text/html; charset=utf-8")
        if url.path == "/api/products":
            params = parse_qs(url.query, keep_blank_values=True)
            q = params.get("q", [""])[0].casefold()
            category = params.get("category", ["all"])[0]
            sort = params.get("sort", ["default"])[0]
            if sort not in ("default", "price_asc", "price_desc"):
                return self.respond(400, {"error": "invalid sort"})
            if category not in ("all", "phones", "tablets", "accessories"):
                return self.respond(400, {"error": "invalid category"})
            items = [p for p in PRODUCTS if q in p["name"].casefold()
                     and (category == "all" or category == p["category"])]
            if sort != "default":
                items.sort(key=lambda p: p["price"], reverse=sort == "price_desc")
            return self.respond(200, {"products": items})
        if url.path.startswith("/api/products/"):
            product = CATALOG.get(url.path.split("/")[-1])
            return self.respond(200, product) if product else self.respond(404, {"error": "product not found"})
        return self.respond(404, {"error": "not found"})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/cart/quote":
            return self.respond(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 &lt; size &lt;= 4096:
                return self.respond(400, {"error": "invalid request length"})
            payload = json.loads(self.rfile.read(size))
        except (ValueError, UnicodeError):
            return self.respond(400, {"error": "invalid JSON"})
        if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
            return self.respond(400, {"error": "items must be a list"})
        items, seen, total, count = [], set(), 0, 0
        for item in payload["items"]:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                return self.respond(400, {"error": "invalid item"})
            product_id, qty = item["id"], item.get("quantity")
            if type(qty) is not int or not 1 &lt;= qty &lt;= 10 or product_id in seen:
                return self.respond(400, {"error": "invalid quantity or duplicate product"})
            product = CATALOG.get(product_id)
            if product is None:
                return self.respond(404, {"error": "product not found"})
            seen.add(product_id)
            subtotal = product["price"] * qty
            total += subtotal
            count += qty
            items.append({**product, "quantity": qty, "subtotal": subtotal})
        return self.respond(200, {"items": items, "count": count, "total": total})


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), ShopHandler) as server:
        print("Local QA Demo Shop: http://127.0.0.1:8000")
        server.serve_forever()
