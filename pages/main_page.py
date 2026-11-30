import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class MainPage(BasePage):
    # --- Шапка: навигация ---
    BTN_CONSTRUCTOR = (By.XPATH,
        "//p[contains(@class,'AppHeader_header__linkText') and text()='Конструктор']")
    BTN_ORDERS_FEED = (By.XPATH,
        "//p[contains(@class,'AppHeader_header__linkText') and text()='Лента Заказов']")

    # --- Ингредиенты ---
    INGREDIENT_CARD = (By.CSS_SELECTOR, "a[class*='BurgerIngredient_ingredient']")
    INGREDIENT_COUNTER = (By.CSS_SELECTOR, "p[class*='counter__num']")

    # --- Корзина конструктора ---
    BASKET_SECTION = (By.CSS_SELECTOR, "section[class*='BurgerConstructor_basket']")
    BTN_CREATE_ORDER = (By.XPATH,
        "//button[contains(@class,'button_button_type_primary') and contains(., 'Оформить')]")
    BASKET_TOTAL = (By.XPATH,
        "//p[contains(@class,'text_type_digits-medium') and contains(@class,'BurgerConstructor')]")

    # --- Модальное окно ---
    MODAL_WINDOW = (By.CSS_SELECTOR, "section[class*='Modal_modal_opened']")
    ORDER_NUMBER_IN_MODAL = (By.XPATH,
        "//section[contains(@class,'Modal_modal_opened')]//h2[contains(@class,'text_type_digits-large')]")

    # Эмуляция HTML5 drag&drop: используется, если ActionChains не дал эффекта
    DRAG_AND_DROP_SCRIPT = """
        function createEvent(type) {
            var event = document.createEvent('CustomEvent');
            event.initCustomEvent(type, true, true, null);
            event.dataTransfer = {
                data: {},
                setData: function(key, value) { this.data[key] = value; },
                getData: function(key) { return this.data[key]; }
            };
            return event;
        }
        function dispatch(element, event) {
            if (element.dispatchEvent) { element.dispatchEvent(event); }
        }
        var source = arguments[0], target = arguments[1];
        dispatch(source, createEvent('dragstart'));
        dispatch(target, createEvent('dragenter'));
        dispatch(target, createEvent('dragover'));
        dispatch(target, createEvent('drop'));
        dispatch(source, createEvent('dragend'));
    """

    # --- Навигация ---
    @allure.step('Кликнуть по кнопке «Конструктор»')
    def click_constructor(self):
        self.click_element(self.BTN_CONSTRUCTOR)

    @allure.step('Кликнуть по кнопке «Лента Заказов»')
    def click_orders_feed(self):
        self.click_element(self.BTN_ORDERS_FEED)

    # --- Ингредиенты ---
    @allure.step('Найти карточку ингредиента {ingredient_name}')
    def _find_ingredient_card(self, ingredient_name):
        """Ищет карточку ингредиента с явным ожиданием: SPA отрисовывает
        список не мгновенно. Раньше здесь был цикл с time.sleep."""
        def find_card(driver):
            for card in self.find_elements(self.INGREDIENT_CARD):
                if ingredient_name in card.text:
                    return card
            return False

        try:
            return self.wait_until(find_card, timeout=10)
        except TimeoutException:
            raise AssertionError(f"Ингредиент '{ingredient_name}' не найден на странице")

    @allure.step('Получить счётчик ингредиента {ingredient_name}')
    def get_counter_by_name(self, ingredient_name):
        card = self._find_ingredient_card(ingredient_name)
        return int(card.find_element(*self.INGREDIENT_COUNTER).text)

    @allure.step('Перетащить ингредиент {ingredient_name} в корзину')
    def add_ingredient_to_order(self, ingredient_name):
        """Перетаскивает ингредиент в корзину с самопроверкой:
        если ActionChains не дал эффекта (типично для Firefox) —
        эмулирует HTML5-события через JavaScript.

        Ожидание изменения счётчика — явное, через WebDriverWait
        (раньше: циклы с time.sleep).
        """
        card = self._find_ingredient_card(ingredient_name)
        target = self.find_element(self.BASKET_SECTION)
        counter_before = self.get_counter_by_name(ingredient_name)

        self.scroll_to_center(card)
        self.scroll_to_center(target)

        # Основной способ: цепочка ActionChains надёжнее drag_and_drop
        self.drag_and_drop(card, target)

        if self._wait_counter_change(ingredient_name, counter_before):
            return

        # Запасной способ: JS-эмуляция drag&drop
        card = self._find_ingredient_card(ingredient_name)
        self.execute_script(self.DRAG_AND_DROP_SCRIPT, card, target)

        if self._wait_counter_change(ingredient_name, counter_before):
            return

        raise AssertionError(
            f"Не удалось перетащить '{ingredient_name}' в корзину: "
            f"счётчик остался {counter_before}"
        )

    def _wait_counter_change(self, ingredient_name, counter_before, timeout=2):
        """Ждёт изменения счётчика ингредиента. Реакция обновляет его не мгновенно."""
        def counter_changed(driver):
            return self.get_counter_by_name(ingredient_name) != counter_before

        try:
            self.wait_until(counter_changed, timeout=timeout)
            return True
        except TimeoutException:
            return False

    @allure.step('Открыть модальное окно ингредиента {ingredient_name}')
    def open_ingredient_modal(self, ingredient_name):
        card = self._find_ingredient_card(ingredient_name)
        # Без скролла карточка может быть перекрыта оверлеем в момент анимации
        self.scroll_to_center(card)
        # JS-клик устойчив к оверлеям и гонкам анимации в Firefox
        self.js_click(card)

    # --- Корзина ---
    @allure.step('Кликнуть «Оформить заказ»')
    def click_create_order(self):
        self.click_element(self.BTN_CREATE_ORDER)

    @allure.step('Получить итоговую стоимость корзины')
    def get_basket_total(self):
        return int(self.get_text(self.BASKET_TOTAL))

    # --- Модальное окно ---
    @allure.step('Проверить, что модальное окно открыто')
    def is_modal_open(self):
        return self.is_element_visible(self.MODAL_WINDOW)

    @allure.step('Получить номер созданного заказа')
    def get_created_order_number(self):
        """Возвращает номер заказа без ведущих нулей.

        Стенд показывает номер не сразу: сначала в окне заглушка
        (пустая строка или 9999), реальный номер подтягивается позже.
        Ждём явным ожиданием до 10 секунд.
        """
        def read_number(driver):
            elements = self.find_elements(self.ORDER_NUMBER_IN_MODAL)
            raw = elements[0].text.strip() if elements else ''
            stripped = raw.lstrip('0')
            if stripped and stripped != '9999':
                return stripped
            return False

        try:
            return self.wait_until(read_number, timeout=10)
        except TimeoutException:
            return '0'
