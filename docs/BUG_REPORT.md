# Báo cáo lỗi hệ thống Toolshop (Môi trường BUGGY)

- **Môi trường kiểm thử:** Toolshop `sprint5-with-bugs`
  - **UI:** `https://with-bugs.practicesoftwaretesting.com/#/` (CI Docker: `http://localhost:4200/#/`)
  - **API:** `https://api-with-bugs.practicesoftwaretesting.com` (CI Docker: `http://localhost:8091`)
- **Tổng số lỗi thật phát hiện:** 5 lỗi độc lập (`BUG-001` – `BUG-005`).
- **Nguồn bằng chứng CI:** Artifact `report-buggy` (bao gồm `report-buggy.html` và thư mục `test-results/`).

---

## Danh sách lỗi thật (Tính điểm)

### BUG-001: API tìm kiếm sản phẩm trả về cả các sản phẩm không khớp từ khóa
- **Mã lỗi:** `BUG-001`
- **Chức năng:** Tìm kiếm sản phẩm qua REST API (`GET /products/search`)
- **Các bước tái hiện:**
  1. Gửi yêu cầu HTTP `GET` tới endpoint `https://api-with-bugs.practicesoftwaretesting.com/products/search?q=wrench` (hoặc mở trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`, nhập từ khóa `wrench` vào ô tìm kiếm và nhấn nút tìm kiếm).
  2. Kiểm tra danh sách tên các sản phẩm trong trường `data` của phản hồi JSON.
- **Kết quả mong đợi:** Hệ thống chỉ trả về các sản phẩm có tên chứa từ khóa `wrench` (không phân biệt chữ hoa/thường), ví dụ: `Adjustable Wrench`.
- **Kết quả thực tế:** API trả về trạng thái `200 OK` nhưng danh sách `data` bao gồm cả các sản phẩm hoàn toàn không chứa từ khóa `wrench`: `['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']`.
- **Test tự động phát hiện:** `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]`
- **Bằng chứng:**
  - Payload phản hồi API ghi nhận trong báo cáo `report-buggy.html` (thuộc artifact `report-buggy`).

---

### BUG-002: API đăng ký tài khoản làm lộ mật khẩu trong dữ liệu phản hồi
- **Mã lỗi:** `BUG-002`
- **Chức năng:** Đăng ký người dùng mới (`POST /users/register`)
- **Các bước tái hiện:**
  1. Chuẩn bị payload JSON hợp lệ để đăng ký người dùng mới (`first_name`, `last_name`, `address`, `city`, `state`, `country`, `postcode`, `phone`, `dob`, `email`, `password`).
  2. Gửi yêu cầu HTTP `POST` tới `https://api-with-bugs.practicesoftwaretesting.com/users/register`.
  3. Kiểm tra nội dung JSON trả về trong response body (mã `201 Created`).
- **Kết quả mong đợi:** Phản hồi `201 Created` chỉ trả về thông tin hồ sơ người dùng (`id`, `first_name`, `last_name`, `email`,...) và tuyệt đối không chứa trường `password` dưới bất kỳ dạng nào.
- **Kết quả thực tế:** Response body trả về vẫn chứa trường `"password"` với chuỗi giá trị `'fdfe63e97413468fa744af3e405ce8a8d9b64682cb1ef45b7a80e11a5c26e9be'`.
- **Test tự động phát hiện:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`
- **Bằng chứng:**
  - Phản hồi JSON chi tiết trong báo cáo `report-buggy.html` (thuộc artifact `report-buggy`).

---

### BUG-003: Giỏ hàng tính sai thành tiền dòng sản phẩm (luôn hiển thị `$0.00`)
- **Mã lỗi:** `BUG-003`
- **Chức năng:** Giỏ hàng – Tính thành tiền từng mục sản phẩm (`Cart Line Total`)
- **Các bước tái hiện:**
  1. Truy cập trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Chọn mở trang chi tiết một sản phẩm còn hàng (ví dụ: `Pliers` có đơn giá `$12.01` hoặc `Bolt Cutters` có đơn giá `$48.41`).
  3. Nhập số lượng là `2` (hoặc `3`) vào ô số lượng và nhấn nút **Add to cart**.
  4. Nhấn vào biểu tượng giỏ hàng trên thanh điều hướng để mở trang thanh toán/giỏ hàng (`/#/checkout`).
  5. Quan sát cột thành tiền (`Total`) của dòng sản phẩm vừa thêm.
- **Kết quả mong đợi:** Thành tiền của dòng sản phẩm bằng `Đơn giá × Số lượng` (ví dụ: `$24.02` với 2 `Pliers` hoặc `$145.23` với 3 `Bolt Cutters`).
- **Kết quả thực tế:** Thành tiền trên dòng sản phẩm hiển thị là `$0.00` (`0.0`).
- **Test tự động phát hiện:**
  - `tests/ui/test_ui_features.py::test_cart_line_total_equals_unit_price_times_quantity`
  - `tests/bdd/test_cart_total.py::test_cart_calculates_line_total_based_on_product_quantity[Pliers-2]`
  - `tests/bdd/test_cart_total.py::test_cart_calculates_line_total_based_on_product_quantity[Bolt Cutters-3]`
  *(Ghi chú: 3 test trên cùng phát hiện 1 lỗi logic tính tiền giỏ hàng nên được gộp tính là 1 lỗi).*
- **Bằng chứng:**
  - Ảnh chụp màn hình lỗi: `docs/screenshots/BUG-003.png`
  - Trace & HTML Report: Artifact `report-buggy` (`report-buggy.html` và `test-results/.../trace.zip`).

---

### BUG-004: Trang chủ không hiển thị thông báo chuẩn `There are no products found.` khi không có kết quả tìm kiếm
- **Mã lỗi:** `BUG-004`
- **Chức năng:** Tìm kiếm & Hiển thị trạng thái rỗng trên danh sách sản phẩm
- **Các bước tái hiện:**
  1. Truy cập trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Nhập một từ khóa không tồn tại (ví dụ: `xyznonexistent999`) vào ô tìm kiếm (`Search`).
  3. Nhấn nút tìm kiếm và quan sát khu vực hiển thị danh sách sản phẩm.
- **Kết quả mong đợi:** Hệ thống hiển thị phần tử thông báo trạng thái rỗng (`data-test="no-results"`) với nội dung chính xác là `"There are no products found."`.
- **Kết quả thực tế:** Phần tử `data-test="no-results"` không tồn tại trên DOM; trang chỉ hiển thị đoạn văn bản `"0 products found for 'xyznonexistent999'"`.
- **Test tự động phát hiện:**
  - `tests/ui/test_ui_features.py::test_search_non_existent_product_shows_no_results`
  - `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results`
  *(Ghi chú: Cả 2 test cùng kiểm tra phần tử thông báo trạng thái rỗng của lưới sản phẩm nên được gộp tính là 1 lỗi).*
- **Bằng chứng:**
  - Ảnh chụp màn hình lỗi: `docs/screenshots/BUG-004.png`
  - Trace & HTML Report: Artifact `report-buggy` (`report-buggy.html` và `test-results/.../trace.zip`).

---

### BUG-005: Form đăng nhập không hiển thị thông báo lỗi validation bắt buộc nhập khi để trống Email và Mật khẩu
- **Mã lỗi:** `BUG-005`
- **Chức năng:** Đăng nhập tài khoản – Kiểm tra hợp lệ dữ liệu đầu vào (`Login Form Validation`)
- **Các bước tái hiện:**
  1. Truy cập trang đăng nhập `https://with-bugs.practicesoftwaretesting.com/#/auth/login`.
  2. Để trống cả hai ô **Your E-mail \*** và **Your password \***.
  3. Nhấn nút **Login**.
  4. Quan sát các thông báo lỗi hiển thị bên dưới từng ô nhập liệu.
- **Kết quả mong đợi:** Hệ thống hiển thị các thông báo lỗi bắt buộc nhập riêng biệt cho từng trường (`data-test="email-error"` với nội dung `"Email is required"` và `data-test="password-error"` với nội dung `"Password is required"`).
- **Kết quả thực tế:** Không xuất hiện phần tử lỗi `data-test="email-error"` hay `data-test="password-error"`; thay vào đó hệ thống gửi request đăng nhập và hiển thị thông báo lỗi chung `"Invalid email or password"`.
- **Test tự động phát hiện:** `tests/ui/test_ui_features.py::test_login_empty_fields_shows_validation_errors`
- **Bằng chứng:**
  - Ảnh chụp màn hình lỗi: `docs/screenshots/BUG-005.png`
  - Trace & HTML Report: Artifact `report-buggy` (`report-buggy.html` và `test-results/.../trace.zip`).

---

## Không tính (Phân loại khác môi trường)

Các test dưới đây thất bại trên bản BUGGY (`sprint5-with-bugs`) do khác biệt về kiến trúc API và cơ chế lưu phiên giữa phiên bản cũ (BUGGY) và phiên bản chuẩn (PROD), không phải lỗi nghiệp vụ chức năng:

| Test thất bại | Phân loại | Lý do chi tiết |
|---|---|---|
| `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored` | **Khác môi trường** | Phiên bản BUGGY (`sprint5-with-bugs`) chưa hỗ trợ endpoint quản lý giỏ hàng phía server (`POST /carts` trả về `404 {"message":"Resource not found"}`). |
| `tests/ui/test_ui_features.py::test_logged_in_user_can_access_account_page` | **Khác môi trường** | Phiên bản BUGGY lưu trữ token xác thực theo cơ chế/khóa khác so với PROD nên trạng thái đăng nhập tái sử dụng qua `storage_state` không được nhận diện khi mở `/#/account` (bị điều hướng về `/#/auth/login`). |