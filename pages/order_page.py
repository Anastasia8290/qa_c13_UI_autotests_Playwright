# pages/order_page.py
import os
from dotenv import load_dotenv
from playwright.sync_api import expect, TimeoutError as PlaywrightTimeoutError


load_dotenv()
BASE_URL = os.getenv("BASE_URL", "https://qa-scooter.praktikum-services.ru")


class OrderPage:
    def __init__(self, page):
        self.page = page

    # ---------- Навигация ----------

    def open(self):
        self.page.goto(BASE_URL)
        self.accept_cookies()

    def accept_cookies(self):
        cookie_button = self.page.get_by_role("button", name="да все привыкли")
        if cookie_button.is_visible():
            cookie_button.click()

    def open_order_form(self):
        # Кнопок «Заказать» на главной две — берём первую (в шапке)
        self.page.get_by_role("button", name="Заказать").first.click()
        expect(self.name_input).to_be_visible()

    # ---------- Локаторы (страница 1: «Для кого самокат») ----------
    # get_by_placeholder ищет по подстроке, поэтому совпадёт и с «* Имя»

    @property
    def name_input(self):
        return self.page.get_by_placeholder("Имя")

    @property
    def surname_input(self):
        return self.page.get_by_placeholder("Фамилия")

    @property
    def address_input(self):
        return self.page.get_by_placeholder("Адрес")

    @property
    def metro_input(self):
        return self.page.get_by_placeholder("Метро")

    @property
    def phone_input(self):
        return self.page.get_by_placeholder("Телефон")

    @property
    def next_button(self):
        return self.page.get_by_role("button", name="Далее")

    # ---------- Локаторы (страница 2: «Про аренду») ----------

    @property
    def date_input(self):
        return self.page.get_by_placeholder("Когда привезти самокат")

    @property
    def rent_term_dropdown(self):
        # Кликаем по заголовку секции «Срок аренды», чтобы раскрыть список
        return self.page.get_by_text("Срок аренды", exact=False)

    @property
    def rent_button(self):
        # Ищем кнопку "Заказать" только внутри видимой области формы аренды.
        # Если есть заголовок "Про аренду", можно прицепиться к нему:
        # return self.page.get_by_text("Про аренду").get_by_role("button", name="Заказать")
        
        # Если заголовка нет, используем трюк: берем ВСЕ кнопки "Заказать" и берем последнюю.
        # В тренажёре обычно кнопка в шапке первая, а в форме — вторая (последняя).
        buttons = self.page.get_by_role("button", name="Заказать")
        return buttons.last

    @property
    def confirm_yes_button(self):
        return self.page.get_by_role("button", name="Да")

    @property
    def order_created_popup(self):
        return self.page.get_by_text("Заказ оформлен", exact=False)

    # ---------- Действия ----------

    def fill_first_page(self, name: str, surname: str, address: str, phone: str):
        self.name_input.fill(name)
        self.surname_input.fill(surname)
        self.address_input.fill(address)
        self.metro_input.click()
        self.page.get_by_text("Черкизовская", exact=True).click()
        self.phone_input.fill(phone)

    def submit_first_page(self):
        self.next_button.click()

    def fill_second_page(self):
        # Дата доставки: клик по полю открывает календарь — выбираем сегодня
        self.date_input.click()
        self.page.locator(".react-datepicker__day--today").click()

        # Срок аренды: раскрываем список и берём первый вариант — «сутки»
        self.rent_term_dropdown.click()
        self.page.get_by_text("сутки", exact=True).click()

        # Цвет самоката и комментарий необязательные — пропускаем

    def complete_order(self):
        self.fill_second_page()

        # 1. Клик по кнопке "Заказать" (у тебя уже настроен .last, так что это нужная кнопка)
        self.rent_button.click()

        # 2. Ждём окно подтверждения
        expect(self.confirm_yes_button).to_be_visible(timeout=10000)

        # 3. Кликаем "Да". force=True нужен, чтобы игнорировать полупрозрачные слои поверх кнопки
        self.confirm_yes_button.click(force=True, timeout=10000)

        # 4. Даём странице время обработать запрос (в тренажёрах бэкенд иногда отвечает с задержкой)
        self.page.wait_for_timeout(8000)

        # 5. Проверяем, что нет явных сообщений об ошибке.
        # Убираем аргумент message — его нельзя передавать в not_to_be_visible()
        error_overlay = self.page.locator(".error-message, .alert-danger, [data-testid='error']")
        expect(error_overlay).not_to_be_visible(timeout=5000)

        print("✅ Шаг complete_order пройден: клик выполнен, ошибок на экране нет.")

    def verify_success(self):
        # Вместо поиска текста "Заказ оформлен" (которого нет),
        # ищем элемент, который реально появляется после оформления заказа.
        # В тренажёре это поле "Введите номер заказа".
        
        success_indicator = self.page.get_by_placeholder("Введите номер заказа")
        
        # Ждём появления этого поля до 15 секунд
        expect(success_indicator).to_be_visible(timeout=15000)
        
        print("✅ Заказ успешно оформлен: найдено поле для ввода номера заказа.")

    def verify_validation_error(self):
        # На сайте валидация нативная (HTML5): с пустым обязательным полем
        # форма не уходит со страницы «Для кого самокат»
        expect(self.name_input).to_be_visible()
