import pytest

@pytest.mark.api
@pytest.mark.smoke
def test_cart_add_product_quantity_two_is_stored(api, new_cart):
    """
    Mục tiêu: Kiểm tra API giỏ hàng lưu đúng sản phẩm và số lượng được thêm vào.
    Điều kiện: Tạo giỏ hàng mới qua fixture new_cart và lấy một sản phẩm còn hàng từ GET /products.
    Kết quả mong đợi: GET /carts/{id} trả về đúng 1 mục với product_id khớp và quantity bằng 2.
    """
    products = api.get("/products", params={"page": 1}).json()["data"]
    product = next(p for p in products if p.get("in_stock", True) and not p.get("is_rental", False))

    added = api.post(f"/carts/{new_cart}", data={"product_id": product["id"], "quantity": 2})
    assert added.ok, added.text()

    cart = api.get(f"/carts/{new_cart}").json()
    assert len(cart["cart_items"]) == 1
    assert cart["cart_items"][0]["product_id"] == product["id"]
    assert cart["cart_items"][0]["quantity"] == 2