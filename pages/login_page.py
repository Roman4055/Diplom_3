import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from urls import LOGIN_URL


class LoginPage(BasePage):
    # Email: <input type="text" name="name"> — имя поля "name"
    EMAIL_INPUT = (By.XPATH, "//input[@name='name' and @type='text']")

    # Пароль: <input type="password" name="Пароль">
    PASSWORD_INPUT = (By.XPATH, "//input[@name='Пароль' and @type='password']")

    # Кнопка «Войти»: primary + size_medium, на этой странице она одна
    BTN_LOGIN = (By.XPATH,
        "//button[contains(@class,'button_button_type_primary') "
        "and contains(@class,'button_button_size_medium') and contains(., 'Войти')]")

    @allure.step('Открыть страницу логина')
    def open(self):
        self.open_url(LOGIN_URL)

    @allure.step('Авторизоваться под пользователем {email}')
    def login(self, email, password):
        self.open()
        self.find_element(self.EMAIL_INPUT).send_keys(email)
        self.find_element(self.PASSWORD_INPUT).send_keys(password)
        self.click_element(self.BTN_LOGIN)
