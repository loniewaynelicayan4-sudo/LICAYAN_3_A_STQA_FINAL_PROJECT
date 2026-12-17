from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.NAME, "user-name")                              # NAME locator
    PASSWORD = (By.ID, "password")                                 # ID locator
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")       # CSS locator
    ERROR_CLOSE = (By.XPATH, "//button[@data-test='error-button']")  # XPath locator
    LOGO = (By.CLASS_NAME, "login_logo")

    def open(self):
        self.visit()

    def enter_credentials(self, username, password):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)

    def submit(self):
        self.click(self.LOGIN_BUTTON)

    def login(self, username, password):
        self.enter_credentials(username, password)
        self.submit()

    def error_message(self):
        return self.text(self.ERROR_MESSAGE)
