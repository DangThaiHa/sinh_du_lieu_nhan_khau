# Sinh dữ liệu cư trú

Đây là script Python dùng để tạo dữ liệu giả lập nhân khẩu và hộ khẩu cho bài tập lớn. Dữ liệu được tạo để phục vụ việc nạp thử và thực nghiệm với MySQL, MongoDB.

Script tạo hai file JSON trong một file ZIP:

- `nhan_khau.json`
- `ho_khau.json`

Dữ liệu là dữ liệu giả lập, không phải thông tin của người dân ngoài thực tế.

## 1. Quy mô mặc định

Khi chạy không truyền tham số, chương trình tạo:

| Nội dung | Số lượng |
|---|---:|
| Nhân khẩu | 1.000.000 |
| Hộ khẩu | 333.788 |
| Thành viên hộ | 1.000.000 |
| Biến động cư trú | 1.000.000 |

Mỗi hộ có từ 2 đến 4 thành viên. Trong bộ dữ liệu mặc định có 5 tỉnh/thành, mỗi tỉnh/thành có 10 phường/xã mẫu.

## 2. Phân bố biến động

Các nhân khẩu được chia thành các nhóm theo số biến động trong `lich_su_bien_dong`:

| Số biến động/người | Số nhân khẩu | Tổng số biến động |
|---:|---:|---:|
| 0 | 717.500 | 0 |
| 1 | 250.000 | 250.000 |
| 10 | 25.000 | 250.000 |
| 50 | 5.000 | 250.000 |
| 100 | 2.500 | 250.000 |
| **Tổng** | **1.000.000** | **1.000.000** |

Như vậy, bốn nhóm 1, 10, 50 và 100 biến động có tổng số bản ghi biến động bằng nhau. Nhóm 0 biến động được giữ lại trong dữ liệu để phản ánh trường hợp nhân khẩu chưa có lịch sử biến động.

## 3. Cấu trúc dữ liệu

### `nhan_khau.json`

Mỗi phần tử có các trường:

```text
nhan_khau
├── _id
├── ma_nhan_khau
├── ho_ten
├── cccd
├── ngay_sinh
├── gioi_tinh
├── noi_sinh
├── nguyen_quan
├── dan_toc
├── ton_giao
├── nghe_nghiep
├── sdt
├── trang_thai
└── lich_su_bien_dong[]
    ├── loai_bien_dong
    ├── dia_chi_den
    ├── phuong_xa
    ├── tinh_thanh
    ├── tu_ngay
    ├── den_ngay
    ├── ly_do
    └── trang_thai_duyet
```

### `ho_khau.json`

Mỗi phần tử có các trường:

```text
ho_khau
├── _id
├── ma_ho_khau
├── dia_chi
│   ├── so_nha_ten_duong
│   ├── phuong_xa
│   └── tinh_thanh
├── ngay_cap
├── chu_ho
│   ├── nhan_khau_id
│   ├── ho_ten
│   └── cccd
└── thanh_vien[]
    ├── nhan_khau_id
    ├── ho_ten
    ├── ngay_sinh
    ├── quan_he_voi_chu_ho
    ├── ngay_nhap_ho
    ├── ngay_roi_ho
    └── trang_thai_cu_tru
```

`nhan_khau_id` trong thông tin chủ hộ và thành viên dùng cùng giá trị `_id` của nhân khẩu tương ứng.

## 4. Định dạng ID và ngày tháng

File đầu ra dùng JSON thông thường:

- `_id` và `nhan_khau_id` là chuỗi gồm 24 ký tự hexadecimal.
- Các trường ngày tháng là chuỗi theo định dạng `YYYY-MM-DD`.
- `ngay_roi_ho` nhận `null` nếu thành viên vẫn đang cư trú.
- `cccd` và `sdt` được lưu dưới dạng chuỗi để giữ số 0 ở đầu.

JSON không có kiểu ObjectId hoặc Date riêng. Khi import vào MongoDB, cần chuyển các trường ID sang `ObjectId` và các trường ngày sang BSON Date. Với MySQL, có thể dùng `CHAR(24)` cho ID và `DATE` cho ngày tháng.

## 5. Yêu cầu và cách chạy

Cần Python 3.9 trở lên. Script chỉ sử dụng thư viện có sẵn của Python, không cần cài thêm package.

Chạy với cấu hình mặc định:

```bash
python sinh_du_lieu.py
```

Sau khi chạy xong, chương trình tạo file:

```text
dulieu_1m_1trieu_bien_dong.zip
```

Bên trong file ZIP có `nhan_khau.json` và `ho_khau.json`.

## 6. Tham số

Có thể thay đổi số nhân khẩu, số hộ, seed và tên file đầu ra:

```bash
python sinh_du_lieu.py --people 4000 --households 1334 --output test.zip
```

Các tham số hiện có:

| Tham số | Mặc định | Ý nghĩa |
|---|---:|---|
| `--people` | `1000000` | Số nhân khẩu cần tạo |
| `--households` | `333788` | Số hộ khẩu cần tạo |
| `--seed` | `42` | Seed dùng để tạo dữ liệu ngẫu nhiên |
| `--output` | `dulieu_1m_1trieu_bien_dong.zip` | Đường dẫn file ZIP đầu ra |
| `--overwrite` | Tắt | Cho phép ghi đè file đầu ra đã tồn tại |

Số nhân khẩu phải chia hết cho 400 để bốn nhóm biến động có tổng số bản ghi bằng nhau. Số hộ phải thỏa mãn điều kiện mỗi hộ có từ 2 đến 4 nhân khẩu.

Nếu file đầu ra đã tồn tại, thêm `--overwrite` để ghi đè:

```bash
python sinh_du_lieu.py --overwrite
```
