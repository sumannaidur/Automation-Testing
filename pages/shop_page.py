"""Page Object Model for the local QA Demo Shop."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC


class ShopPage:
    SEARCH = (By.ID, "search")
    SEARCH_BUTTON = (By.CSS_SELECTOR, "#search-form button")
    CATEGORY = (By.ID, "category")
    SORT = (By.ID, "sort")
    RESULTS = (By.ID, "results")
    CARDS = (By.CSS_SELECTOR, ".product-card")
    PRICES = (By.CSS_SELECTOR, ".product-price")
    CART_COUNT = (By.ID, "cart-count")
    CART_TOTAL = (By.ID, "cart-total")
    ERROR = (By.ID, "error")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    def _ready(self, attribute=None, expected=None):
        def complete(driver):
            results = driver.find_element(*self.RESULTS)
            return results.get_attribute("aria-busy") == "false" and (
                attribute is None or results.get_attribute(attribute) == expected
            )
        self.wait.until(complete)
        assert not self.driver.find_element(*self.ERROR).text

    def open(self):
        self.driver.get(self.base_url)
        self._ready()
        return self

    def search(self, query):
        field = self.wait.until(EC.element_to_be_clickable(self.SEARCH))
        field.clear()
        if query:
            field.send_keys(query)
        self.driver.find_element(*self.SEARCH_BUTTON).click()
        self._ready("data-query", query)

    def filter_category(self, category):
        Select(self.driver.find_element(*self.CATEGORY)).select_by_value(category)
        self._ready("data-category", category)

    def sort_by(self, order):
        Select(self.driver.find_element(*self.SORT)).select_by_value(order)
        self._ready("data-sort", order)

    def product_ids(self):
        return [card.get_attribute("data-id") for card in self.driver.find_elements(*self.CARDS)]

    def prices(self):
        return [int(p.get_attribute("data-price")) for p in self.driver.find_elements(*self.PRICES)]

    def add(self, product_id):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'button[data-add="{product_id}"]'))).click()

    def remove(self, product_id):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'button[data-remove="{product_id}"]'))).click()

    def expect_cart(self, count, total):
        self.wait.until(lambda d: d.find_element(*self.CART_COUNT).text == str(count)
                        and d.find_element(*self.CART_TOTAL).text == str(total))
        assert not self.driver.find_element(*self.ERROR).text
