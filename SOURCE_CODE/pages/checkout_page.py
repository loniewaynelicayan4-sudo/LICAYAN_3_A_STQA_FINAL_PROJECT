"""Checkout step one: customer information."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE = (By.ID, "continue")
    CANCEL = (By.ID, "cancel")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def fill(self, first, last, postal):
        self.type(self.FIRST_NAME, first)
        self.type(self.LAST_NAME, last)
        self.type(self.POSTAL_CODE, postal)

    def value(self, locator):
        return self.find(locator).get_attribute("value")

    def submit(self):
        self.click(self.CONTINUE)

    def cancel(self):
        self.click(self.CANCEL)

    def error_message(self):
        return self.text(self.ERROR)
