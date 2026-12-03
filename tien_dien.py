"""Nghiệp vụ tính tiền điện bậc thang cho một tổ dân phố, Điện lực EVN Hà Nội.

Mỗi hộ là một list: [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới] (kWh). Điện tiêu thụ = chỉ số mới - chỉ số cũ.
Bảng giá bậc thang (minh họa, chưa gồm VAT) là list các bộ (số kWh của bậc, đơn giá đồng/kWh); bậc cuối có số kWh None (không giới hạn).
Các hàm tính toán viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]
SAMPLE_CUSTOMERS = [
    ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
    ["PE002", "Trần Thị Lan", 880, 920],
    ["PE003", "Lê Minh Tâm", 5040, 5440],
    ["PE004", "Đỗ Khánh Vy", 300, 300],
]


def make_customers():
    """Có sẵn. Trả về bản sao danh sách hộ mẫu."""
    return [c[:] for c in SAMPLE_CUSTOMERS]


def money(amount):
    """Có sẵn. 505350 -> "505.350đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    """Có sẵn. Số kWh tiêu thụ của một hộ."""
    return customer[3] - customer[2]


def bill(kwh, tiers):
    """Tiền điện (đồng) của kwh kWh theo bảng tiers. Đệ quy trên các bậc, không vòng lặp."""
    if kwh <= 0 or not tiers:
        return 0
    limit, price = tiers[0]
    used = kwh if limit is None or kwh < limit else limit
    return used * price + bill(kwh - used, tiers[1:])


def breakdown(kwh, tiers, level=1):
    """List bộ (bậc, số kWh, tiền) cho các bậc có dùng điện, bậc 1 trước. Đệ quy, không vòng lặp."""
    if kwh <= 0 or not tiers:
        return []
    limit, price = tiers[0]
    used = kwh if limit is None or kwh < limit else limit
    return [(level, used, used * price)] + breakdown(kwh - used, tiers[1:], level + 1)


def total_bill(customers, tiers):
    """Tổng tiền điện của mọi hộ. Đệ quy trên list hộ, không vòng lặp."""
    if not customers:
        return 0
    return bill(usage(customers[0]), tiers) + total_bill(customers[1:], tiers)


def top_user(customers):
    """Hộ dùng nhiều kWh nhất; bằng nhau lấy hộ đứng trước; rỗng trả None. Đệ quy, không vòng lặp, không max()."""
    if not customers:
        return None
    if len(customers) == 1:
        return customers[0]
    rest_top = top_user(customers[1:])
    if usage(customers[0]) >= usage(rest_top):
        return customers[0]
    return rest_top


def find_customer(customers, code):
    """Tìm hộ theo mã khách hàng (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    normalized_code = code.strip().upper()
    for customer in customers:
        if customer[0].strip().upper() == normalized_code:
            return customer
    return None


def update_reading(customers, code, reading_text):
    """Ghi chỉ số mới cho hộ có mã code, trả về hộ đó. Lỗi (dữ liệu giữ nguyên): "Không có khách hàng <MÃ>",
    "Chỉ số phải là số nguyên không âm", "Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)"."""
    normalized_code = code.strip().upper()
    customer = find_customer(customers, normalized_code)
    if customer is None:
        raise ValueError(f"Không có khách hàng {normalized_code}")

    clean_text = str(reading_text).strip()
    if not clean_text.isascii() or not clean_text.isdigit():
        raise ValueError("Chỉ số phải là số nguyên không âm")
    new_reading = int(clean_text)

    old_reading = customer[2]
    if new_reading < old_reading:
        raise ValueError(f"Chỉ số mới không được nhỏ hơn chỉ số cũ ({old_reading})")

    customer[3] = new_reading
    return customer
