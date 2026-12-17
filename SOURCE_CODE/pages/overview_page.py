"""Checkout step two (overview) and the order-complete page."""
from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class OverviewPage(BasePage):
    NAMES = (By.CSS_SELECTOR, ".cart_item [data-test='inventory-item-name']")
    PRICES = (By.CSS_SELECTOR, ".cart_item [data-test='inventory-item-price']")
    SUBTOTAL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL = (By.CSS_SELECTOR, "[data-test='total-label']")
    FINISH = (By.ID, "finish")
    CANCEL = (By.ID, "cancel")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    COMPLETE_TEXT = (By.CSS_SELECTOR, "[data-test='complete-text']")
    BACK_HOME = (By.ID, "back-to-products")

    def names(self):
        return self.texts(self.NAMES)

    def item_prices(self):
        return [Decimal(p.replace("$", "")) for p in self.texts(self.PRICES)]

    def amount(self, locator):
        return Decimal(self.text(locator).split("$")[1])

    def finish(self):
        self.click(self.FINISH)

    def cancel(self):
        self.click(self.CANCEL)

    def back_home(self):
        self.click(self.BACK_HOME)
