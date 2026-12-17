"""Shared Selenium actions. Every page class inherits from BasePage."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import config


class BasePage:
    def __init__(self, driver, base_url=config.BASE_URL):
        self.driver = driver
        self.base_url = base_url.rstrip("/") + "/"
        self.wait = WebDriverWait(driver, config.TIMEOUT)

    def visit(self, path=""):
        self.driver.get(self.base_url + path)

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def count(self, locator):
        """Number of matching elements right now (0 is a valid answer)."""
        return len(self.driver.find_elements(*locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        self.find(locator).send_keys(text)

    def text(self, locator):
        return self.find(locator).text

    def texts(self, locator):
        return [element.text for element in self.find_all(locator)]

    def is_visible(self, locator, timeout=config.TIMEOUT):
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def url_contains(self, part):
        try:
            return self.wait.until(EC.url_contains(part))
        except TimeoutException:
            return False
