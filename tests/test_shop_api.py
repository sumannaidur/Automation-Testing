"""HTTP contract, validation and boundary tests using Python's standard library."""
import json
from operator import gt
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

pytestmark = pytest.mark.api


def request(base_url, path, payload=None, raw=None):
    data = raw if raw is not None else (json.dumps(payload).encode() if payload is not None else None)
    req = Request(base_url + path, data=data, headers={"Content-Type": "application/json"})
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        assert response.headers.get_content_type() == "application/json"
        return response.status, json.load(response)


def test_catalog_contract(base_url):
    status, body = request(base_url, "/api/products")
    assert status == 200
    products = body["products"]
    assert len(products) == 4
    assert len({p["id"] for p in products}) == 4
    assert all(set(p) == {"id", "name", "category", "price"} and type(p["price"]) is int and gt(p["price"], 0) for p in products)


def test_search_and_empty_results(base_url):
    status, body = request(base_url, "/api/products?q=PHONE")
    assert status == 200
    assert {p["id"] for p in body["products"]} == {"phone", "case"}
    assert request(base_url, "/api/products?q=unknown") == (200, {"products": []})


@pytest.mark.parametrize("order,expected", [("price_asc", [500, 900]), ("price_desc", [900, 500])])
def test_category_and_sort(base_url, order, expected):
    status, body = request(base_url, "/api/products?" + urlencode({"category": "accessories", "sort": order}))
    assert status == 200
    assert [p["price"] for p in body["products"]] == expected


@pytest.mark.parametrize("query", ["sort=unknown", "category=unknown"])
def test_invalid_query(base_url, query):
    status, body = request(base_url, "/api/products?" + query)
    assert status == 400
    assert "error" in body


def test_product_detail_and_not_found(base_url):
    status, product = request(base_url, "/api/products/phone")
    assert status == 200 and product["price"] == 12000
    assert request(base_url, "/api/products/missing")[0] == 404


def test_cart_quote_totals(base_url):
    status, body = request(base_url, "/api/cart/quote", {"items": [
        {"id": "phone", "quantity": 2}, {"id": "case", "quantity": 3}
    ]})
    assert status == 200
    assert body["count"] == 5 and body["total"] == 25500
    assert [item["subtotal"] for item in body["items"]] == [24000, 1500]


def test_empty_cart(base_url):
    assert request(base_url, "/api/cart/quote", {"items": []}) == (
        200, {"items": [], "count": 0, "total": 0}
    )


@pytest.mark.parametrize("quantity", [0, -1, 11, True, "2", None])
def test_invalid_quantity(base_url, quantity):
    status, body = request(base_url, "/api/cart/quote", {"items": [{"id": "phone", "quantity": quantity}]})
    assert status == 400 and "error" in body


def test_upper_quantity_boundary(base_url):
    status, body = request(base_url, "/api/cart/quote", {"items": [{"id": "case", "quantity": 10}]})
    assert status == 200 and body["total"] == 5000 and body["count"] == 10


def test_unknown_product_in_cart(base_url):
    assert request(base_url, "/api/cart/quote", {"items": [{"id": "missing", "quantity": 1}]})[0] == 404


def test_duplicate_product_in_cart(base_url):
    item = {"id": "phone", "quantity": 1}
    assert request(base_url, "/api/cart/quote", {"items": [item, item]})[0] == 400


@pytest.mark.parametrize("payload", [{}, {"items": None}, {"items": [1]}, {"items": [{"id": []}]}])
def test_invalid_payload_shape(base_url, payload):
    assert request(base_url, "/api/cart/quote", payload)[0] == 400


def test_malformed_json(base_url):
    assert request(base_url, "/api/cart/quote", raw=b"{broken")[0] == 400
