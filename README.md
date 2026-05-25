# May Workflow (Django)

## Tính năng
- Quản lý đơn hàng qua các trạng thái workflow xưởng may.
- Dashboard tổng hợp số lượng theo trạng thái.
- CRUD đơn hàng, tìm kiếm/lọc theo trạng thái.
- Lưu lịch sử chuyển trạng thái (`StatusHistory`).
- Lưu nhật ký thao tác người dùng (`UserActionLog`).
- Quản lý dữ liệu chi tiết cho cắt, thiết kế, may, gập, trả hàng qua Django Admin.

## Cài đặt
```bash
python -m venv .venv
source .venv/bin/activate
pip install django pillow
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Truy cập:
- Dashboard: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Mô hình dữ liệu chính
- `Customer`, `WorkOrder`, `FabricCode`, `Material`
- `WorkOrderMaterial` (liên kết nhiều-nhiều có thuộc tính)
- `DesignTask`, `SewingTask`, `FoldingTask`, `ReturnTask`
- `StatusHistory`, `UserActionLog`, `WorkerProfile`
