"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    # Trường hợp cơ sở: hết danh sách giao dịch từ chỉ số i
    if i >= len(txs):
        return 0

    _, kind, amount = txs[i]
    delta = amount if kind == "NAP" else -amount
    # Phần ghép: cộng biến động hiện tại với số dư đệ quy từ chỉ số i + 1
    return delta + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    total = 0
    for _, kind, amount in txs:
        if kind == "NAP":
            total += amount
        elif kind == "CHI":
            total -= amount
    return total


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return (net_rec(txs), "đệ quy")
    return (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    if i >= len(txs):
        return None

    current_tx = txs[i]
    best_rest = largest_spend(txs, i + 1)

    if current_tx[1] != "CHI":
        return best_rest

    # Dùng >= để ưu tiên current_tx (đứng trước) khi số tiền CHI bằng nhau
    if best_rest is None or current_tx[2] >= best_rest[2]:
        return current_tx
    return best_rest


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    kind = kind_text.strip().upper()
    if kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")

    raw_amount = amount_text.strip()
    if not raw_amount.isdigit() or int(raw_amount) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(raw_amount)

    current_balance = net_loop(txs)
    if kind == "CHI" and amount > current_balance:
        raise ValueError(f"Số dư không đủ: còn {money(current_balance)}")

    new_code = f"ZP{len(txs) + 1:03d}"
    new_tx = [new_code, kind, amount]
    txs.append(new_tx)
    return new_tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    rows = []
    for n in sizes:
        big_txs = make_big_txs(n)
        rec_sec = timeit.timeit(lambda: net_rec(big_txs), number=number)
        loop_sec = timeit.timeit(lambda: net_loop(big_txs), number=number)
        rows.append((n, (rec_sec / number) * 1000.0, (loop_sec / number) * 1000.0))
    return rows


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    big_txs = make_big_txs(n)
    try:
        net_rec(big_txs)
        return False
    except RecursionError:
        return True