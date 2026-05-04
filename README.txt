# 🌸 WEBSITE BÁN HOA TƯƠI

---

## 1. Mô tả đề tài

Website bán hoa tươi được xây dựng bằng **Python (Django)**, phục vụ cho mục đích học tập và nâng cao kỹ năng lập trình web.

Hệ thống cho phép:

* Người dùng xem danh sách sản phẩm
* Đặt hàng và theo dõi đơn hàng
* Quản trị viên quản lý đơn hàng và theo dõi thống kê

---

## 2. Công nghệ sử dụng

* **Ngôn ngữ:** Python
* **Framework:** Django
* **Cơ sở dữ liệu:** SQLite
* **Frontend:** HTML, CSS, Bootstrap
* **Thư viện hỗ trợ:**

  * Django ORM
  * Chart.js (hiển thị biểu đồ)

---

## 3. Cấu trúc dự án (chi tiết)

```
DJANGO_PROJECT/
│
├── config/                # Cấu hình project Django
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py        # Cấu hình chung
│   ├── urls.py            # URL toàn project
│   └── wsgi.py
│
├── core/                  # App chính
│   ├── migrations/        # Migration database
│   ├── static/
│   │   ├── admin/
│   │   │   └── custom.css
│   │   └── images/
│   │
│   ├── templates/
│   │   └── core/
│   │       ├── base.html
│   │       ├── home.html
│   │       ├── login.html
│   │       ├── register.html
│   │       ├── admin_dashboard.html
│   │       ├── my_orders.html
│   │       ├── order_detail.html
│   │       ├── bank_payment.html
│   │       ├── change_password.html
│   │       └── change_password_done.html
│   │
│   ├── admin.py
│   ├── apps.py
│   ├── models.py          # Định nghĩa bảng DB
│   ├── views.py           # Xử lý logic
│   ├── urls.py            # Routing app
│   ├── validators.py
│   └── tests.py
│
├── media/                 # Lưu ảnh sản phẩm
├── db.sqlite3             # Database
├── manage.py
├── requirements.txt
└── README.md
```

---

## 4. Các chức năng hệ thống

### Người dùng

* Xem danh sách sản phẩm
* Tìm kiếm và sắp xếp sản phẩm
* Đăng ký / đăng nhập / đăng xuất
* Đặt hàng
* Xem đơn hàng của mình
* Hủy đơn (khi trạng thái pending)

### Quản trị viên

* Xem dashboard quản trị
* Duyệt đơn hàng
* Từ chối đơn hàng
* Xem thống kê:

  * Tổng đơn
  * Doanh thu
  * Biểu đồ trạng thái đơn
  * Doanh thu theo tháng
  * Top sản phẩm bán chạy

---

## 5. Kết nối cơ sở dữ liệu

* Sử dụng **SQLite**
* Cấu hình trong `settings.py`
* Django ORM quản lý truy vấn

Các bảng chính:

* User
* Product
* Order
* OrderItem

---

## 6. Hiển thị dữ liệu (Seed Data)

Dữ liệu được tạo thông qua:

* Django Admin
* Quá trình đặt hàng của user

Bao gồm:

* Sản phẩm hoa
* Đơn hàng
* Thống kê dashboard

---

## 7. Giao diện

* Sử dụng Bootstrap để thiết kế responsive
* Layout thống nhất thông qua `base.html`
* Dashboard có:

  * Card thống kê
  * Bảng đơn hàng
  * Biểu đồ Chart.js

---

## 8. Template Inheritance

Sử dụng cơ chế kế thừa template của Django:

* `base.html` → layout chung
* Các trang con dùng:

```django
{% extends 'core/base.html' %}
```

Giúp:

* Giảm lặp code
* Dễ bảo trì

---

## 9. Luồng xử lý đơn hàng

```
User đặt hàng
      ↓
Trạng thái: pending
      ↓
Admin xử lý:
    → approved (đã duyệt)
    → rejected (từ chối)
      ↓
User có thể:
    → cancelled (đã hủy)
```

---

## 10. Phân quyền hệ thống

* **Guest:**

  * Xem sản phẩm

* **User (đăng nhập):**

  * Đặt hàng
  * Xem đơn
  * Hủy đơn

* **Admin (staff):**

  * Truy cập dashboard
  * Duyệt / từ chối đơn
  * Xem thống kê

---

## 11. Bảo mật hệ thống

* Sử dụng Django Authentication
* CSRF Protection cho form
* Password hashing
* Validation mật khẩu
* Phân quyền bằng:

  * `login_required`
  * `staff_member_required`

---

## 12. Kiểm thử hệ thống

Đã kiểm thử:

* Đăng ký / đăng nhập
* Đặt hàng
* Hủy đơn
* Duyệt / từ chối đơn
* Dashboard hiển thị đúng dữ liệu
* Biểu đồ hoạt động chính xác

---

## 13. Hướng dẫn chạy thử chương trình

### Bước 1: Cài thư viện

```
pip install -r requirements.txt
```

### Bước 2: Migration

```
python manage.py migrate
```

### Bước 3: Chạy server

```
python manage.py runserver
```

### Bước 4: Truy cập

* Trang chính: http://127.0.0.1:8000/
* Admin: http://127.0.0.1:8000/admin/

---

## 14. Tài khoản demo

### Admin

* Username: admin
* Password: duanhoa123

### User

* Username: Duong_Em
* Password: duanhoa123

---

## 15. Ghi chú

* Hệ thống hỗ trợ 4 trạng thái đơn:

  * pending
  * approved
  * rejected
  * cancelled

* Dashboard đã được cải tiến:

  * Hiển thị riêng trạng thái "Đã hủy"
  * Biểu đồ thống kê chính xác

* Dữ liệu được cập nhật realtime theo đơn hàng

---