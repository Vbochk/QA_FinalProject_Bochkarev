import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class BasePage:
    DEFAULT_TIMEOUT = 15

    def scroll_to_element(self, element: WebElement):
        """Скроллит к указанному элементу"""
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", element)
        time.sleep(0.5)

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, self.DEFAULT_TIMEOUT)

    def open(self, url: str):
        with allure.step(f"Открываем страницу: {url}"):
            self.driver.get(url)

    def get_current_url(self) -> str:
        return self.driver.current_url

    def find(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_clickable(self, locator: tuple) -> WebElement:
        return self.wait.until(EC.element_to_be_clickable(locator))

    def find_all(self, locator: tuple) -> list:
        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def is_visible(self, locator: tuple, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def click(self, locator: tuple):
        self.find_clickable(locator).click()

    def fill(self, locator: tuple, text: str):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator: tuple) -> str:
        return self.find(locator).text

    def js_click(self, locator: tuple):
        element = self.find(locator)
        self.driver.execute_script("arguments[0].click();", element)

    def scroll_to(self, locator: tuple):
        element = self.find(locator)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)

    def wait_for_url_contains(self, fragment: str, timeout: int = 10):
        WebDriverWait(self.driver, timeout).until(EC.url_contains(fragment))

    def take_screenshot(self, name: str = "screenshot"):
        screenshot = self.driver.get_screenshot_as_png()
        allure.attach(screenshot, name=name,
                      attachment_type=allure.attachment_type.PNG)
