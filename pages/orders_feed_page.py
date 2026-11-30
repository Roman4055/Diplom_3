import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class OrdersFeedPage(BasePage):
    # --- Заголовок страницы ---
    PAGE_TITLE = (By.XPATH, "//h1[contains(text(),'Лента заказов')]")

    # --- Счётчики (привязаны к подписям над ними) ---
    COUNTER_ALL_TIME = (By.XPATH,
        "//p[contains(text(),'Выполнено за все время')]"
        "/following::p[contains(@class,'text_type_digits-large')][1]")
    COUNTER_TODAY = (By.XPATH,
        "//p[contains(text(),'Выполнено за сегодня')]"
        "/following::p[contains(@class,'text_type_digits-large')][1]")

    # --- Номера заказов в блоке статусов ---
    STATUS_NUMBERS = (By.XPATH, "//li[contains(@class,'text_type_digits-default')]")

    # --- Методы получения данных ---

    @allure.step('Получить счётчик «Выполнено за все время»')
    def get_counter_all_time(self):
        """Число «Выполнено за все время». Пробелы-разряды убираем."""
        return int(self.get_text(self.COUNTER_ALL_TIME).replace(' ', ''))

    @allure.step('Получить счётчик «Выполнено за сегодня»')
    def get_counter_today(self):
        return int(self.get_text(self.COUNTER_TODAY).replace(' ', ''))

    @allure.step('Получить номера заказов в блоке статусов')
    def get_status_numbers(self):
        """Все номера заказов в блоке статусов («В работе» + «Готовы»).

        Чистим пробелы и переносы: свежий номер может отрисовываться
        несколькими текстовыми узлами («0» + «4988»).
        """
        numbers = []
        for el in self.find_elements(self.STATUS_NUMBERS):
            raw = ''.join(el.text.split()).replace('#', '')
            if raw:
                numbers.append(raw.lstrip('0'))
        return numbers

    @allure.step('Проверить, что открыта лента заказов')
    def is_page_open(self):
        return self.is_element_visible(self.PAGE_TITLE)

    @allure.step('Ждать появления заказа {order_number} в ленте')
    def wait_for_order_in_feed(self, order_number, timeout=20):
        """Ждёт появления номера заказа в ленте (В работе + Готовы).

        Возвращает True, если номер найден, иначе False.
        """
        expected = str(order_number).lstrip('0')

        def order_in_feed(driver):
            if expected in self.get_status_numbers():
                return True
            self.refresh_page()
            return False

        try:
            self.wait_until(order_in_feed, timeout=timeout)
            return True
        except TimeoutException:
            return False

    @allure.step('Ждать роста счётчиков ленты заказов')
    def wait_counters_grow(self, before_all, before_today, timeout=30):
        """Ждёт, пока оба счётчика ленты превысят исходные значения.

        Возвращает кортеж (after_all, after_today) на момент успеха
        или последние прочитанные значения, если время вышло.
        """
        last = (before_all, before_today)

        def counters_grew(driver):
            nonlocal last
            after_all = self.get_counter_all_time()
            after_today = self.get_counter_today()
            last = (after_all, after_today)
            if after_all > before_all and after_today > before_today:
                return last
            self.refresh_page()
            return False

        try:
            return self.wait_until(counters_grew, timeout=timeout)
        except TimeoutException:
            return last
