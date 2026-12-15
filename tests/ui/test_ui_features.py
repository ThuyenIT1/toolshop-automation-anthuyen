import re
import pytest
from playwright.sync_api import Page, expect
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.account_page import AccountPage
from pages.contact_page import ContactPage


@pytest.mark.ui
def test_search_non_existent_product_shows_no_results(page: Page):
    """
    Mục tiêu: Kiểm tra hệ thống thông báo khi tìm kiếm từ khóa không tồn tại.
    Điều kiện: Người dùng đang ở trang chủ Toolshop.
    Kết quả mong đợi: Hiển thị thông báo 'There are no products found.' và không có sản phẩm nào.
    """
    home = HomePage(page)
    home.open()
    home.search("xyznonexistent999")

    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.ui
def test_sort_products_by_price_ascending(page: Page):
    """
    Mục tiêu: Kiểm tra chức năng sắp xếp sản phẩm theo giá tăng dần.
    Điều kiện: Trang chủ đã tải xong danh sách sản phẩm mặc định.
    Kết quả mong đợi: Danh sách giá sản phẩm hiển thị theo thứ tự từ thấp đến cao.
    """
    home = HomePage(page)
    home.open()
    home.sort_by("price,asc")

    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert len(prices) > 0
    assert prices == sorted(prices)


@pytest.mark.ui
def test_filter_by_hammer_category(page: Page):
    """
    Mục tiêu: Kiểm tra chức năng lọc sản phẩm theo danh mục 'Hammer'.
    Điều kiện: Người dùng đang ở trang chủ và tích chọn bộ lọc 'Hammer'.
    Kết quả mong đợi: Mọi sản phẩm hiển thị sau khi lọc đều chứa từ khóa 'hammer'.
    """
    home = HomePage(page)
    home.open()
    home.filter_by_category("Hammer")

    expect(home.product_names.first).to_be_visible()
    titles = home.product_names.all_inner_texts()
    assert len(titles) > 0
    for title in titles:
        assert "hammer" in title.lower()


@pytest.mark.ui
def test_product_detail_displays_correct_name_and_price(page: Page):
    """
    Mục tiêu: Kiểm tra trang chi tiết sản phẩm hiển thị đúng tên và đơn giá.
    Điều kiện: Sản phẩm 'Combination Pliers' hiển thị trên trang chủ.
    Kết quả mong đợi: Tên sản phẩm khớp chính xác và đơn giá lớn hơn 0.
    """
    home = HomePage(page)
    home.open()
    product = home.open_product("Combination Pliers")

    expect(product.name).to_have_text("Combination Pliers")
    assert product.price() > 0


@pytest.mark.ui
def test_cart_line_total_equals_unit_price_times_quantity(page: Page):
    """
    Mục tiêu: Kiểm tra giỏ hàng tính đúng thành tiền của từng dòng sản phẩm.
    Điều kiện: Thêm sản phẩm 'Combination Pliers' với số lượng 2 vào giỏ hàng.
    Kết quả mong đợi: Thành tiền trên dòng sản phẩm bằng đơn giá nhân với 2.
    """
    home = HomePage(page)
    home.open()
    product = home.open_product("Pliers")
    unit_price = product.price()
    product.add_to_cart(quantity=2)

    expect(product.cart_quantity).to_have_text("2")
    cart = product.go_to_cart()
    expect(cart.line_prices.first).to_be_visible()

    totals = cart.line_totals()
    assert totals[0] == pytest.approx(unit_price * 2)


@pytest.mark.ui
def test_login_empty_fields_shows_validation_errors(page: Page):
    """
    Mục tiêu: Kiểm tra validation khi nhấn đăng nhập mà bỏ trống email và mật khẩu.
    Điều kiện: Người dùng đang ở trang đăng nhập /auth/login.
    Kết quả mong đợi: Hiển thị thông báo lỗi bắt buộc nhập cho cả hai trường.
    """
    login = LoginPage(page)
    login.open()
    login.login("", "")

    expect(login.email_error).to_be_visible()
    expect(login.password_error).to_be_visible()


@pytest.mark.ui
def test_logged_in_user_can_access_account_page(logged_in_page: Page):
    """
    Mục tiêu: Kiểm tra người dùng đã đăng nhập qua storage_state truy cập được trang tài khoản.
    Điều kiện: Sử dụng fixture logged_in_page đã lưu trạng thái đăng nhập hợp lệ.
    Kết quả mong đợi: Trang tài khoản mở thành công với tiêu đề 'My account'.
    """
    account = AccountPage(logged_in_page)
    account.open()

    expect(logged_in_page).to_have_url(re.compile(r".*/account$"))
    expect(account.title).to_have_text("My account")
 
 
@pytest.mark.ui
def test_contact_invalid_email_shows_error(page: Page):
    """
    Mục tiêu: Kiểm tra validation khi nhập định dạng email không hợp lệ ở form Contact.
    Điều kiện: Điền các trường hợp lệ nhưng email sai định dạng ('invalid-email').
    Kết quả mong đợi: Hiển thị thông báo lỗi email không hợp lệ.
    """
    contact = ContactPage(page)
    contact.open()
    contact.fill_form(
        first="An",
        last="Thuyen",
        email="invalid-email",
        subject="webmaster",
        message="This is a valid test message with at least fifty characters in length.",
    )
    contact.submit()

    expect(contact.email_error).to_have_text("Email format is invalid")