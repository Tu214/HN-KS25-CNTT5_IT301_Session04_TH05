# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | Không nhập thêm | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)` và (nếu `<= 500` GD và có CHI) `Khoản chi lớn nhất: <mã> <tiền>` | Không có khoản CHI hoặc lịch sử rỗng: không in dòng khoản chi lớn nhất (hàm trả `None`); lịch sử `> 500` GD: dùng vòng lặp, không gọi đệ quy |
| 2 | Loại (`str`), số tiền (`str`) | `Đã ghi <mã>. Số dư: <tiền>` | Loại sai: `Lỗi: Loại phải là NAP hoặc CHI`<br>Tiền sai: `Lỗi: Số tiền phải là số nguyên dương`<br>Chi vượt số dư: `Lỗi: Số dư không đủ: còn <tiền>` |
| 3 | Không nhập thêm | `Đã nạp lịch sử <tổng_số> giao dịch.` | Không có |
| 4 | Không nhập thêm | Bảng `n \| đệ quy (ms) \| vòng lặp (ms)` với các giá trị `200, 400, 800` và dòng trạng thái 5.000 giao dịch | Đệ quy 5.000 GD quá giới hạn stack: `Đệ quy với 5000 giao dịch: gặp RecursionError` |
| 5 / Menu chính | Lựa chọn `1-5` (`str`) | Chọn `5` in thông báo thoát và dừng vòng lặp | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `txs = make_txs()`, lặp in menu chính và đọc lựa chọn `1-5`.
2. Chọn `1`: gọi `balance(txs)` để chọn `net_rec` (`len(txs) <= 500`) hoặc `net_loop` (`len(txs) > 500`); in số dư, cách tính, tổng số giao dịch và khoản chi lớn nhất nếu `len(txs) <= 500`.
3. Chọn `2`: gọi `add_tx(txs, kind_text, amount_text)`; nếu hợp lệ thì thêm vào cuối `txs` và in xác nhận, nếu `ValueError` thì in `Lỗi: <thông báo>` và giữ nguyên `txs`.
4. Chọn `3`: gọi `make_big_txs(20000)`, nối vào `txs` và in tổng số giao dịch hiện tại.
5. Chọn `4`: chạy `benchmark((200, 400, 800))`, in bảng thời gian (ms) và kiểm tra `recursion_fails(5000)`.
6. Chọn `5`: in thông báo tạm biệt và kết thúc; nhập sai lựa chọn menu chính thì in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch (ví dụ `txs` có 3 phần tử chỉ số `0, 1, 2`):

```text
Đỉnh stack (gọi sau cùng)
+-----------------------+
| net_rec(txs, i=3)     | -> trả về 0 (cơ sở i >= len(txs))
+-----------------------+
| net_rec(txs, i=2)     | -> delta_2 + 0
+-----------------------+
| net_rec(txs, i=1)     | -> delta_1 + (delta_2 + 0)
+-----------------------+
| net_rec(txs, i=0)     | -> delta_0 + (delta_1 + delta_2)
+-----------------------+
Đáy stack (gọi đầu tiên)
```

Với `n` giao dịch, số khung gọi cùng lúc tối đa là `n + 1` khung, bao gồm cả lời gọi cơ sở.

Do đó, bộ nhớ phụ (kể cả call stack) là `O(n)`.

Với 5.000 giao dịch, số khung gọi vượt quá `sys.getrecursionlimit()` nên có thể gây ra `RecursionError`.

## 4. Đệ quy và vòng lặp

### 4.1. Giới hạn đệ quy

Giá trị `sys.getrecursionlimit()` trên máy đo:

`(Điền giá trị trả về từ sys.getrecursionlimit() trên máy của bạn, mặc định thường là 1000)`

### 4.2. Thông tin môi trường đo

- Phiên bản Python: (Điền phiên bản Python)
- Cấu hình máy đo: (Điền cấu hình máy tính)

### 4.3. Bảng đo thời gian

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | (Điền số đo) | (Điền số đo) |
| 400 | (Điền số đo) | (Điền số đo) |
| 800 | (Điền số đo) | (Điền số đo) |

### 4.4. So sánh đệ quy và vòng lặp

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | `O(n)`, thường chậm hơn vòng lặp do chi phí tạo và trả khung gọi hàm | `O(n)`, thường nhanh hơn nhờ duyệt trực tiếp trong một khung hàm |
| Bộ nhớ phụ | `O(n)` trên call stack | `O(1)` (chỉ dùng vài biến vô hướng) |
| An toàn với lịch sử dài | Dễ gặp `RecursionError` khi `n` vượt giới hạn đệ quy | An toàn với lịch sử hàng chục hoặc hàng trăm nghìn giao dịch |

### 4.5. Trường hợp 5.000 giao dịch

Khi gọi đệ quy với 5.000 giao dịch, chương trình có thể gặp lỗi:

```text
Đệ quy với 5000 giao dịch: gặp RecursionError
```

Nguyên nhân: số lần gọi hàm đệ quy vượt quá giới hạn đệ quy của Python.

### 4.6. Vì sao không tăng giới hạn đệ quy?

Tăng `sys.setrecursionlimit()` chỉ đẩy lùi ngưỡng lỗi tạm thời mà không khắc phục bản chất tốn bộ nhớ stack `O(n)` và chậm hơn vòng lặp.

Nếu lịch sử tiếp tục tăng lên, chương trình vẫn có nguy cơ tràn stack hoặc tiêu tốn nhiều bộ nhớ hơn mức cần thiết.

Vì vậy, với lịch sử giao dịch lớn, nên sử dụng vòng lặp thay vì đệ quy.