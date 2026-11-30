import os

import allure

from pages.login_page import LoginPage

# Креденшелы берутся из файла .env в корне проекта.
ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')


def _load_env_file(path):
    """Читает .env в формате KEY=VALUE и кладёт в os.environ (без перезаписи)."""
    if not os.path.exists(path):
        return
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, _, value = line.partition('=')
            os.environ.setdefault(key.strip(), value.strip())


_load_env_file(ENV_PATH)

EMAIL = os.environ.get('SB_EMAIL', '')
PASSWORD = os.environ.get('SB_PASSWORD', '')


@allure.step('Авторизоваться и собрать заказ (булка + начинка + оформление)')
def create_order(driver, main_page):
    """Логин, булка + начинка + кнопка оформления."""
    if not EMAIL or not PASSWORD:
        raise AssertionError(
            'Нет учетных данных: создай файл .env в корне проекта со строками\n'
            'SB_EMAIL=почта\nSB_PASSWORD=пароль'
        )
    login_page = LoginPage(driver)
    login_page.login(EMAIL, PASSWORD)

    main_page.add_ingredient_to_order('Краторная булка')
    main_page.add_ingredient_to_order('Говяжий метеорит')
    main_page.click_create_order()
    return main_page
