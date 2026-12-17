from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    ITEMS = (By.CSS_SELECTOR, ".cart_item")
    NAMES = (By.CSS_SELECTOR, ".cart_item [data-test='inventory-item-name']")
    PRICES = (By.CSS_SELECTOR, ".cart_item [data-test='inventory-item-price']")
    QUANTITIES = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    REMOVE_BUTTONS = (By.XPATH, "//div[@class='cart_item']//button[text()='Remove']")
    CONTINUE_SHOPPING = (By.ID, "continue-shopping")
    CHECKOUT = (By.ID, "checkout")

    def open(self):
        self.visit("cart.html")

    def names(self):
        return [e.text for e in self.driver.find_elements(*self.NAMES)]

    def remove_all(self):
        while self.count(self.REMOVE_BUTTONS):
            before = self.count(self.ITEMS)
            self.click(self.REMOVE_BUTTONS)
            self.wait.until(lambda d: len(d.find_elements(*self.ITEMS)) < before)

    def continue_shopping(self):
        self.click(self.CONTINUE_SHOPPING)

    def checkout(self):
        self.click(self.CHECKOUT)
