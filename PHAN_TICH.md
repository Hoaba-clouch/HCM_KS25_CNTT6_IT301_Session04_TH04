# Phân tích và thiết kế: tiền điện bậc thang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (Xem tiền điện, 2 cách) | Menu phụ `choice` (`str`: `"1"` hoặc `"2"`); nếu `"2"` nhập thêm `code` (`str`) | Chọn `1`: in từng hộ `<mã> \| <tên> \| <kWh> kWh \| <tiền>`. Chọn `2`: in từng bậc `Bậc <i>: <kWh> kWh = <tiền>` (**Bẫy 1:** `50 kWh` chỉ 1 bậc, `51 kWh` có 1 kWh bậc 2, `> 400 kWh` dùng bậc 6). | **Bẫy 2 (0 kWh):** chọn `1` in `0 kWh \| 0đ`; chọn `2` in `Tháng này không dùng điện.`. **Bẫy 3 (mã sai):** in `Lỗi: Không có khách hàng <MÃ>`. **Bẫy 4 (menu phụ sai):** in `Lựa chọn không hợp lệ.` |
| 2 (Ghi chỉ số mới) | `code` (`str`), `reading_text` (`str`, số nguyên không âm) | Cập nhật chỉ số mới (cho phép bằng chỉ số cũ) và in `Đã ghi <MÃ>: <kWh> kWh, <tiền>.` | **Bẫy 3 (dữ liệu sai, giữ nguyên danh sách):** in `Lỗi: Không có khách hàng <MÃ>`, `Lỗi: Chỉ số phải là số nguyên không âm`, hoặc `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)`. |
| 3 (Tổng tiền cả tổ) | Không cần nhập thêm (dùng `customers`, `TIERS`) | In `Tổng tiền điện cả tổ: <tiền>` | Tổ rỗng (`[]`): tổng là `0đ`. |
| 4 (Hộ dùng nhiều nhất) | Không cần nhập thêm (dùng `customers`) | In `Dùng nhiều nhất: <mã> - <tên> (<kWh> kWh)` (bằng nhau lấy hộ đứng trước) | Tổ rỗng (`[]`): in `Chưa có khách hàng nào.` |
| 5 & Menu chính | `choice` (`str`: `"1"`–`"5"`) | Gọi chức năng 1–4; chọn `"5"` in `Đã chốt sổ ghi điện. Tạm biệt!` và thoát | **Bẫy 4 (menu chính sai):** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại. |

## 2. Luồng chương trình

```text
Khởi tạo customers = make_customers()
Lặp vô hạn:
    In menu chính (1..5)
    Đọc choice = input("Chọn chức năng (1-5): ").strip()
    Nếu choice == "1":
        In menu phụ (1: tất cả các hộ, 2: chi tiết bậc của một hộ)
        Đọc lựa chọn phụ:
            Nếu "1" -> duyệt in "<mã> | <tên> | <kWh> kWh | <tiền>"
            Nếu "2" -> đọc mã hộ; không có in "Lỗi: Không có khách hàng <MÃ>"; nếu 0 kWh in "Tháng này không dùng điện."; ngược lại gọi breakdown và in từng bậc
            Khác -> in "Lựa chọn không hợp lệ."
    Ngược lại nếu choice == "2":
        Đọc code, reading_text
        Thử update_reading(customers, code, reading_text):
            Thành công -> in "Đã ghi <MÃ>: <kWh> kWh, <tiền>."
            Bắt ValueError -> in "Lỗi: <thông báo>"
    Ngược lại nếu choice == "3":
        In "Tổng tiền điện cả tổ: <tiền>" từ total_bill(customers, TIERS)
    Ngược lại nếu choice == "4":
        Gọi top = top_user(customers); nếu None in "Chưa có khách hàng nào.", ngược lại in hộ dùng nhiều nhất
    Ngược lại nếu choice == "5":
        In "Đã chốt sổ ghi điện. Tạm biệt!" và thoát vòng lặp
    Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Bốn hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| `bill` | `kwh <= 0` hoặc `tiers` rỗng -> trả về `0` | Lấy bậc đầu `(limit, price) = tiers[0]`, tính `used` (`kwh` nếu `limit is None` hoặc `kwh < limit`, ngược lại `limit`), trả về `used * price + bill(kwh - used, tiers[1:])` | Mỗi bước cắt `tiers[1:]` giảm đi 1 bậc và trừ `used` khỏi `kwh`, nên sau tối đa `len(tiers)` bước chắc chắn hết bậc hoặc `kwh <= 0`. |
| `breakdown` | `kwh <= 0` hoặc `tiers` rỗng -> trả về `[]` | Lấy bậc đầu `(limit, price)`, tính `used`, trả về `[(level, used, used * price)] + breakdown(kwh - used, tiers[1:], level + 1)` | Giống `bill`: mỗi bước giảm `tiers` đi 1 phần tử và giảm `kwh` nên dừng sau tối đa `len(tiers)` bước. |
| `total_bill` | `customers` rỗng (`[]`) -> trả về `0` | Tính `bill(usage(customers[0]), tiers) + total_bill(customers[1:], tiers)` | Mỗi bước bỏ hộ đầu tiên `customers[1:]`, độ dài danh sách giảm đi 1 nên dừng sau `len(customers)` bước. |
| `top_user` | `customers` rỗng -> `None`; còn 1 hộ -> `customers[0]` | Gọi `rest_top = top_user(customers[1:])`; nếu `usage(customers[0]) >= usage(rest_top)` trả về `customers[0]`, ngược lại trả về `rest_top` | Mỗi bước cắt `customers[1:]` giảm 1 hộ nên luôn rút về 1 hộ (hoặc rỗng) sau hữu hạn bước; dùng `>=` bảo đảm bằng nhau lấy hộ đứng trước. |

Chạy tay `bill(230, TIERS)`:

| Tầng | kWh còn lại | Bậc | kWh tính ở bậc | Tiền bậc |
|---|---|---|---|---|
| 1 | `230` | Bậc 1 `(50, 1893)` | `50` | `94.650đ` |
| 2 | `180` | Bậc 2 `(50, 1956)` | `50` | `97.800đ` |
| 3 | `130` | Bậc 3 `(100, 2271)` | `100` | `227.100đ` |
| 4 | `30` | Bậc 4 `(100, 2860)` | `30` | `85.800đ` |
| 5 | `0` | Cơ sở (`kwh <= 0`) | `0` | `0đ` (quay lên cộng tổng = `505.350đ`) |

## 4. Độ sâu đệ quy

- **Độ sâu đệ quy của `bill`:** Phụ thuộc vào **số bậc** (`len(tiers)`), **không** phụ thuộc vào số kWh. Với bảng `TIERS` gồm 6 bậc (bậc 6 có giới hạn `None` nhận toàn bộ phần vượt 400 kWh trong 1 bước), `bill` sâu tối đa **7 tầng** (6 bậc + 1 tầng cơ sở `kwh == 0`) ngay cả khi tiêu thụ `100.000` kWh.
- **Độ sâu đệ quy của `total_bill` (và `top_user`):** Phụ thuộc tuyến tính vào **số hộ dân `n`** (`len(customers)`), cần `n + 1` tầng gọi (với `total_bill`, tại mỗi hộ lại gọi thêm tối đa `7` tầng của `bill`).
- **Nếu tổ có 2.000 hộ:** Giới hạn độ sâu đệ quy mặc định của Python (`sys.getrecursionlimit()`) khoảng `1.000`. Khi `n = 2.000`, `total_bill` và `top_user` cần tới `2.001` khung ngăn xếp, vượt quá giới hạn này và làm chương trình sập với lỗi `RecursionError`. Với quy mô vài nghìn hộ trở lên, cần thay phần duyệt danh sách hộ bằng vòng lặp (hoặc chia đôi danh sách).
