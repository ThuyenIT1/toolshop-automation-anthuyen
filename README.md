![CI](https://github.com/ThuyenIT1/toolshop-automation-anthuyen/actions/workflows/ci.yml/badge.svg)

## Kết quả CI

![CI xanh](docs/screenshots/ci-green.png)

## Trace Viewer

![Trace Viewer](docs/screenshots/trace-viewer.png)# toolshop-automation-anthuyen

| Test | Công cụ | AI viết gì | Sai ở đâu | Em sửa thành | Commit |
|---|---|---|---|---|---|
| `test_contact_invalid_email_shows_error` | Gemini | Sinh test điền form Contact với email `invalid-email` và kiểm tra `expect(contact.errors.first).to_be_visible()` | Assertion viết lỏng: chỉ kiểm tra phần tử lỗi đầu tiên hiển thị, không xác định lỗi thuộc trường nào và không kiểm tra đúng nội dung chữ | Thêm locator `email_error = page.get_by_test_id("email-error")` vào `ContactPage` và đổi sang `expect(contact.email_error).to_have_text("Email format is invalid")` | `fb5964d` |