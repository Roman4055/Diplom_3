import allure
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    # --- Навигация: единственное место, где страницы работают с URL ---
    @allure.step('Открыть страницу {url}')
    def open_url(self, url):
        self.driver.get(url)

    @allure.step('Получить текущий URL')
    def get_current_url(self):
        return self.driver.current_url

    @allure.step('Перезагрузить страницу')
    def refresh_page(self):
        self.driver.refresh()

    # --- Явные ожидания ---
    @allure.step('Ждать выполнения условия')
    def wait_until(self, condition, timeout=None):
        """Ждёт, пока condition(driver) вернёт истинное значение.

        Возвращает результат condition (это может быть элемент,
        кортеж значений и т.п.). По истечении timeout бросает
        TimeoutException.
        """
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(condition)

    @allure.step('Найти элемент по локатору')
    def find_element(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    @allure.step('Найти все элементы по локатору')
    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    # --- Действия с элементами ---
    @allure.step('Кликнуть по элементу')
    def click_element(self, locator):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        try:
            element.click()
        except ElementClickInterceptedException:
            # Оверлей или анимация перекрывают элемент — кликаем через JS
            self.js_click(element)

    @allure.step('Кликнуть по элементу через JavaScript')
    def js_click(self, element):
        self.execute_script('arguments[0].click();', element)

    @allure.step('Получить текст элемента')
    def get_text(self, locator):
        return self.find_element(locator).text

    @allure.step('Прокрутить элемент в центр экрана')
    def scroll_to_center(self, element):
        self.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

    @allure.step('Перетащить элемент на цель')
    def drag_and_drop(self, source, target):
        ActionChains(self.driver).click_and_hold(source).move_to_element(target).release().perform()

    @allure.step('Выполнить JavaScript на странице')
    def execute_script(self, script, *args):
        return self.driver.execute_script(script, *args)

    # --- Проверки видимости ---
    @allure.step('Проверить видимость элемента')
    def is_element_visible(self, locator):
        try:
            self.wait.until(EC.visibility_of_element_located(locator))
            return True
        except Exception:
            return False

    @allure.step('Проверить, что элемент скрыт')
    def is_element_invisible(self, locator):
        try:
            self.wait.until(EC.invisibility_of_element_located(locator))
            return True
        except Exception:
            return False
