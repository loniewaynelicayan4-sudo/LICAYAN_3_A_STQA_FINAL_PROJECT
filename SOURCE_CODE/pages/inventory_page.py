from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    DESCRIPTIONS = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    IMAGES = (By.CSS_SELECTOR, "img.inventory_item_img")
    SORT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    ADD_BUTTONS = (By.XPATH, "//button[starts-with(@data-test,'add-to-cart')]")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    @staticmethod
    def _button(action, product):
        slug = product.lower().replace(" ", "-")
        return (By.CSS_SELECTOR, f'[data-test="{action}-{slug}"]')

    def is_loaded(self):
        return self.url_contains("inventory.html") and self.text(self.TITLE) == "Products"

    def add(self, *products):
        for product in products:
            self.click(self._button("add-to-cart", product))

    def remove(self, product):
        self.click(self._button("remove", product))

    def add_every_product(self):
        """Click each Add button once, even if a click does nothing (defective accounts)."""
        slugs = [b.get_attribute("data-test") for b in self.find_all(self.ADD_BUTTONS)]
        for slug in slugs:
            self.click((By.CSS_SELECTOR, f'[data-test="{slug}"]'))

    def badge_count(self):
        badges = self.driver.find_elements(*self.CART_BADGE)
        return int(badges[0].text) if badges else 0

    def names(self):
        return self.texts(self.NAMES)

    def prices(self):
        return [Decimal(p.replace("$", "")) for p in self.texts(self.PRICES)]

    def image_sources(self):
        return [img.get_attribute("src") for img in self.find_all(self.IMAGES)]

    def sort_by(self, value):
        Select(self.find(self.SORT)).select_by_value(value)

    def open_cart(self):
        self.click(self.CART_LINK)

    def logout(self):
        self.click(self.MENU_BUTTON)
        self.click(self.LOGOUT_LINK)
