"""Independent browser scenarios; each starts with a fresh local shop."""
import pytest
from pages.shop_page import ShopPage

pytestmark = pytest.mark.ui


@pytest.fixture
def shop(browser, base_url):
    return ShopPage(browser, base_url).open()


def test_homepage_catalog(shop):
    assert shop.driver.title == "QA Demo Shop"
    assert set(shop.product_ids()) == {"phone", "tablet", "case", "charger"}


def test_search_is_case_insensitive(shop):
    shop.search("PHONE")
    assert set(shop.product_ids()) == {"phone", "case"}


def test_no_search_matches_and_clear(shop):
    shop.search("missing-item")
    assert shop.product_ids() == []
    shop.search("")
    assert len(shop.product_ids()) == 4


def test_category_filter_and_price_sort(shop):
    shop.filter_category("accessories")
    assert set(shop.product_ids()) == {"case", "charger"}
    shop.sort_by("price_desc")
    assert shop.prices() == [900, 500]
    shop.sort_by("price_asc")
    assert shop.prices() == [500, 900]


def test_cart_add_quantity_and_remove(shop):
    shop.expect_cart(0, 0)
    shop.add("phone")
    shop.expect_cart(1, 12000)
    shop.add("case")
    shop.expect_cart(2, 12500)
    shop.add("case")
    shop.expect_cart(3, 13000)
    shop.remove("case")
    shop.expect_cart(1, 12000)
    shop.remove("phone")
    shop.expect_cart(0, 0)
