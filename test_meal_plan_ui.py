import os
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv
from pages.base_page import BasePage

load_dotenv()


class LoginPage(BasePage):
    """
    Страница авторизации Tandoor (/accounts/login/)
    Исправленные локаторы на основе реального HTML
    """

    # Правильные локаторы из HTML страницы
    _USERNAME_INPUT = (By.ID, "id_login")  # В HTML name="login"
    _PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")
    _REMEMBER_CHECKBOX = (By.CSS_SELECTOR, "input[name='remember']")
    _SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")  # Кнопка "Войти"
    _SIGNUP_BUTTON = (By.CSS_SELECTOR, "a[href='/accounts/signup/']")
    _FORGOT_PASSWORD = (By.CSS_SELECTOR, "a[href='/accounts/password/reset/']")

    # После успешного входа
    _USER_AVATAR = (By.CSS_SELECTOR, ".v-avatar, .navbar .dropdown-toggle")
    _LOGOUT_BUTTON = (By.CSS_SELECTOR, "a[href*='logout']")

    # Сообщения об ошибках
    _ERROR_ALERT = (By.CSS_SELECTOR, ".alert-danger, .errorlist")

    @allure.step("Открываем страницу входа")
    def open_login(self, base_url: str):
        """Открывает страницу /accounts/login/"""
        login_url = f"{base_url}/accounts/login/"
        print(f"[LoginPage] Открываем: {login_url}")
        super().open(login_url)

        # Ждём загрузки формы
        self.wait_for_login_form()

    @allure.step("Ждём загрузки формы входа")
    def wait_for_login_form(self, timeout: int = 10):
        """Ожидает появления формы входа"""
        try:
            self.wait.until(EC.presence_of_element_located(self._USERNAME_INPUT))
            print("[LoginPage] Форма входа загружена")
            return True
        except Exception as e:
            print(f"[LoginPage] Форма не загрузилась: {e}")
            # Делаем скриншот для отладки
            self.take_screenshot("login_form_not_loaded")
            raise

    @allure.step("Авторизуемся с логином: {username}")
    def login(self, username: str = None, password: str = None, remember: bool = True):
        """
        Выполняет вход в систему

        Args:
            username: Имя пользователя (из .env если не указан)
            password: Пароль (из .env если не указан)
            remember: Запомнить меня (по умолчанию True)
        """
        username = username or os.getenv("TANDOOR_USERNAME", "")
        password = password or os.getenv("TANDOOR_PASSWORD", "")

        print(f"[LoginPage] Вход с пользователем: {username}")

        # Заполняем форму
        self.fill(self._USERNAME_INPUT, username)
        self.fill(self._PASSWORD_INPUT, password)

        # Отмечаем "Запомнить меня" если нужно
        if remember:
            checkbox = self.find(self._REMEMBER_CHECKBOX)
            if not checkbox.is_selected():
                checkbox.click()
                print("[LoginPage] Отмечено 'Запомнить меня'")

        # Делаем скриншот перед отправкой
        self.take_screenshot("before_login_submit")

        # Отправляем форму
        self.click(self._SUBMIT_BUTTON)
        print("[LoginPage] Форма отправлена")

        # Ждём редиректа
        self.wait_for_login_complete()

    @allure.step("Ожидаем завершения входа")
    def wait_for_login_complete(self, timeout: int = 15):
        """Ожидает успешного входа (редирект на главную)"""
        try:
            # Ждём либо редирект на главную, либо появление аватара
            self.wait.until(
                EC.any_of(
                    EC.url_contains("/"),
                    EC.presence_of_element_located(self._USER_AVATAR)
                )
            )
            print("[LoginPage] Вход выполнен успешно")
            self.take_screenshot("after_login_success")
            return True
        except Exception as e:
            print(f"[LoginPage] Ошибка при входе: {e}")
            # Проверяем, не появилась ли ошибка
            if self.is_visible(self._ERROR_ALERT, timeout=3):
                error_text = self.get_text(self._ERROR_ALERT)
                print(f"[LoginPage] Ошибка входа: {error_text}")
                self.take_screenshot("login_error")
            raise

    def is_logged_in(self) -> bool:
        """Проверяет, выполнен ли вход"""
        # Проверяем по наличию аватара или по URL
        if self.is_visible(self._USER_AVATAR, timeout=3):
            return True

        # Или по редиректу с /accounts/login/
        current_url = self.get_current_url()
        if "/accounts/login" not in current_url and "/" in current_url:
            return True

        return False

    def get_login_error(self) -> str:
        """Возвращает текст ошибки входа, если есть"""
        if self.is_visible(self._ERROR_ALERT, timeout=2):
            return self.get_text(self._ERROR_ALERT)
        return ""