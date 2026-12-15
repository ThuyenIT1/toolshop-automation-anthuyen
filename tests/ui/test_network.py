import json
import re
import pytest
from playwright.sync_api import expect
from pages.home_page import HomePage

EMPTY_PAGE = {
    "current_page": 1,
    "data": [],
    "from": None,
    "last_page": 1,
    "per_page": 9,
    "to": None,
    "total": 0,
}


@pytest.mark.ui
def test_home_without_images_still_lists_products(page):
    """
    Mục tiêu: Kiểm tra trang chủ vẫn hoạt động bình thường khi tài nguyên hình ảnh bị chặn.
    Điều kiện: Đăng ký route chặn các file ảnh (.png, .jpg, .jpeg, .webp, .avif, .svg) trước khi mở trang.
    Kết quả mong đợi: Có ít nhất một request ảnh bị chặn và danh sách tên sản phẩm vẫn hiển thị.
    """
    aborted_urls = []

    def abort_images(route):
        aborted_urls.append(route.request.url)
        route.abort()

    page.route(re.compile(r"\.(png|jpe?g|webp|avif|svg)(\?.*)?$", re.IGNORECASE), abort_images)

    home = HomePage(page)
    home.open()

    assert len(aborted_urls) > 0
    expect(home.product_names.first).to_be_visible()


@pytest.mark.ui
def test_home_with_empty_product_list_shows_no_results(page):
    """
    Mục tiêu: Kiểm tra trạng thái rỗng của lưới sản phẩm khi API không trả về dữ liệu.
    Điều kiện: Giả lập phản hồi API danh sách sản phẩm (/products) bằng dữ liệu rỗng EMPTY_PAGE.
    Kết quả mong đợi: Hiển thị thông báo 'There are no products found.' và không có thẻ sản phẩm nào.
    """
    def mock_empty_products(route):
        if re.search(r"/products(\?.*)?$", route.request.url):
            route.fulfill(
                status=200,
                content_type="application/json",
                body=json.dumps(EMPTY_PAGE),
            )
        else:
            route.continue_()

    page.route("**/products*", mock_empty_products)

    home = HomePage(page)
    home.open()

    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)