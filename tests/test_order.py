# tests/test_order.py
from playwright.sync_api import expect
from pages.order_page import OrderPage


def test_successful_order(page):
    """Позитивный сценарий: заказ оформлен успешно."""
    order_page = OrderPage(page)
    order_page.open()
    order_page.open_order_form()

    order_page.fill_first_page(
        name="Иван",
        surname="Иванов",
        address="ул. Примерная, д. 1",
        phone="+79991234567",
    )
    order_page.submit_first_page()
    order_page.complete_order()

    order_page.verify_success()


def test_empty_required_field(page):
    """Негативный сценарий: обязательное поле (имя) пустое."""
    order_page = OrderPage(page)
    order_page.open()
    order_page.open_order_form()

    # Заполняем всё, кроме имени
    order_page.surname_input.fill("Иванов")
    order_page.address_input.fill("ул. Примерная, д. 1")
    order_page.metro_input.click()
    order_page.page.get_by_text("Черкизовская", exact=True).click()
    order_page.phone_input.fill("+79991234567")

    order_page.submit_first_page()

    # Форма не ушла дальше — валидация сработала
    order_page.verify_validation_error()


def test_invalid_phone_format(page):
    """Негативный сценарий: телефон в неверном формате."""
    order_page = OrderPage(page)
    order_page.open()
    order_page.open_order_form()

    order_page.fill_first_page(
        name="Иван",
        surname="Иванов",
        address="ул. Примерная, д. 1",
        phone="не_телефон",
    )
    order_page.submit_first_page()

    # Форма не ушла на второй шаг — поле «Имя» по-прежнему на экране
    expect(order_page.name_input).to_be_visible()
