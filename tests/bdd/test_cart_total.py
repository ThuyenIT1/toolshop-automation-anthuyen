import pytest
from playwright.sync_api import Page, expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui]

scenarios("cart_total.feature")


@pytest.fixture
def scenario_context():
    return {}


@given("I am on the Toolshop home page")
def open_home_page(page: Page):
    home = HomePage(page)
    home.open()


@when(parsers.parse('I open the product "{product_name}"'))
def open_product_detail(page: Page, scenario_context: dict, product_name: str):
    home = HomePage(page)
    product = home.open_product(product_name)
    scenario_context["product"] = product
    scenario_context["unit_price"] = product.price()


@when(parsers.parse("I add {quantity:d} items to the cart"))
def add_items_to_cart(scenario_context: dict, quantity: int):
    product = scenario_context["product"]
    product.add_to_cart(quantity=quantity)
    expect(product.cart_quantity).to_have_text(str(quantity))


@when("I navigate to the shopping cart")
def go_to_cart(scenario_context: dict):
    product = scenario_context["product"]
    cart = product.go_to_cart()
    expect(cart.line_prices.first).to_be_visible()
    scenario_context["cart"] = cart


@then(parsers.parse('the cart should display "{product_name}" with line total matching {quantity:d} times the unit price'))
def verify_cart_line_total(scenario_context: dict, product_name: str, quantity: int):
    cart = scenario_context["cart"]
    unit_price = scenario_context["unit_price"]

    expect(cart.product_titles.first).to_have_text(product_name)
    totals = cart.line_totals()
    assert totals[0] == pytest.approx(unit_price * quantity)