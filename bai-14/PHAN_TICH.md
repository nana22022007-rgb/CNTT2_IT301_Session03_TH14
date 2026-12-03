# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | `seed` (`int >= 0`), `counter` (`int >= 0`), `mod` (`int >= 1`) | `int`: giá trị `(seed ^ counter) % mod` tính bằng lũy thừa nhị phân đệ quy | - **Bẫy 1 (`counter == 0`, `mod > 1`)**: trả về `1`<br>- **Bẫy 2 (`mod == 1`)**: trả về `0` (kể cả khi `counter == 0`)<br>- **Bẫy 3 (`seed > mod`)**: chuẩn hóa `seed % mod` nên vẫn trả đúng<br>- **Bẫy 5 (`counter = 5.000`, `10^9`)**: chạy `O(log n)` (~31 lời gọi), < 2s, không `RecursionError` |
| `otp_value_v2(seed, counter, mod)` | `seed` (`int >= 0`), `counter` (`int >= 0`), `mod` (`int >= 1`) | `int`: cùng giá trị với `otp_value_v1`, tính bằng lũy thừa nhị phân vòng lặp | - **Bẫy 1–3, 5**: kết quả giống hệt `otp_value_v1`, bộ nhớ `O(1)` không dùng call stack |
| `otp_message(seed, counter, mod)` | `seed` (`int`), `counter` (`int`), `mod` (`int`) | `str`: `"Mã xác thực lần <counter>: <6 chữ số>"` (thêm `0` ở đầu) | - **Bẫy 1**: `"Mã xác thực lần 0: 000001"`<br>- **Bẫy 2**: `"Mã xác thực lần <counter>: 000000"`<br>- **Bẫy 4 (`counter < 0` / không phải `int` / `bool`)**: `"Bộ đếm không hợp lệ."`<br>- **Bẫy 4 (`mod < 1` hoặc `mod > 1.000.000` / `bool`)**: `"Cấu hình thiết bị không hợp lệ."` |

## 2. Giải pháp 1 (`otp_value_v1` — Lũy thừa nhị phân bằng đệ quy)

- **Ý tưởng:** Áp dụng chia để trị trên số mũ `counter`: mỗi bước giảm một nửa `counter` để tính `half = base^(counter // 2) % mod`. Sau đó bình phương `half` rồi lấy dư `% mod`; nếu `counter` lẻ thì nhân thêm `base` và lấy dư `% mod`. Nhờ giữ phần dư ở mọi phép nhân, giá trị trung gian luôn nhỏ hơn `mod * mod`.
- **Minh họa trên ví dụ ở mục 1 (`seed = 7`, `counter = 3`, `mod = 1000000`):**
  - `otp_value_v1(7, 3, 1000000)` gọi `otp_value_v1(7, 1, 1000000)` -> gọi `otp_value_v1(7, 0, 1000000)` trả về `1`.
  - Tại `counter = 1` (lẻ): `(1 * 1) % 1000000 = 1`, nhân thêm `7` -> `(1 * 7) % 1000000 = 7`.
  - Tại `counter = 3` (lẻ): `(7 * 7) % 1000000 = 49`, nhân thêm `7` -> `(49 * 7) % 1000000 = 343`.
- **Mã giả:**
```text
HÀM otp_value_v1(seed, counter, mod):
    NẾU mod == 1: TRẢ VỀ 0
    NẾU counter == 0: TRẢ VỀ 1
    base = seed % mod
    half = otp_value_v1(base, counter // 2, mod)
    squared = (half * half) % mod
    NẾU counter % 2 == 0:
        TRẢ VỀ squared
    TRẢ VỀ (squared * base) % mod
```
- **Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:**
  1. *Điểm dừng (base case) là gì và có luôn đạt tới không?* Có hai điểm dừng: `mod == 1` trả `0`, và `counter == 0` trả `1`. Vì `counter >= 0` và mỗi bước đệ quy chia đôi nguyên `counter // 2`, `counter` giảm nghiêm ngặt và chắc chắn chạm `0`.
  2. *Bài toán con có nhỏ hơn bài toán ban đầu không?* Có, `counter // 2` nhỏ hơn ít nhất một nửa so với `counter`.
  3. *Giả sử bài toán con trả về đúng, kết quả tổng hợp có đúng không?* Có: với `half = base^(counter // 2) % mod`, nếu `counter = 2k` thì `half² % mod = base^(2k) % mod`; nếu `counter = 2k + 1` thì `(half² * base) % mod = base^(2k+1) % mod`.
  - **Độ sâu call stack lớn nhất:** `⌊log₂(counter)⌋ + 1` khung ngăn xếp (với `counter = 10⁹`, độ sâu tối đa là **31** khung — an toàn tuyệt đối, không bao giờ gặp `RecursionError`).

## 3. Giải pháp 2 (`otp_value_v2` — Lũy thừa nhị phân bằng vòng lặp)

- **Ý tưởng:** Biểu diễn `counter` dưới dạng nhị phân và duyệt từng bit từ thấp đến cao bằng vòng lặp `while exp > 0`. Nếu bit hiện tại bằng `1` (`exp % 2 == 1`), nhân dồn `base` vào `result` rồi lấy dư `% mod`; sau mỗi vòng bình phương `base = (base * base) % mod` và dịch phải `exp //= 2`.
- **Minh họa trên ví dụ ở mục 1 (`seed = 7`, `counter = 3`, `mod = 1000000`):**
  - Khởi tạo: `result = 1`, `base = 7`, `exp = 3` (nhị phân `11₂`).
  - Vòng 1 (`exp = 3` lẻ): `result = (1 * 7) % 1000000 = 7`; `base = 49`; `exp = 1`.
  - Vòng 2 (`exp = 1` lẻ): `result = (7 * 49) % 1000000 = 343`; `base = 2401`; `exp = 0`.
  - Kết thúc vòng lặp, trả về `343`.
- **Mã giả:**
```text
HÀM otp_value_v2(seed, counter, mod):
    NẾU mod == 1: TRẢ VỀ 0
    result = 1
    base = seed % mod
    exp = counter
    TRONG KHI exp > 0:
        NẾU exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp = exp // 2
    TRẢ VỀ result
```
- **Ba câu hỏi kiểm tra (nếu là đệ quy); độ sâu call stack lớn nhất:** Không áp dụng đệ quy (dùng vòng lặp `while`), độ sâu call stack bổ sung là **0** (không gian phụ `O(1)`).

## 4. Đo thời gian và số lời gọi

Đo bằng `timeit` (trung bình trên `1000` lần chạy mỗi kích thước với `seed = 123457`, `mod = 999983`):

| Kích thước (`counter`) | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| `100` | `0.00000332` | `0.00000251` | 8 | 0 (1 hàm, 7 vòng lặp) |
| `200` | `0.00000360` | `0.00000285` | 9 | 0 (1 hàm, 8 vòng lặp) |
| `400` | `0.00000415` | `0.00000432` | 10 | 0 (1 hàm, 9 vòng lặp) |
| `800` | `0.00000664` | `0.00000296` | 11 | 0 (1 hàm, 10 vòng lặp) |
| `1.000.000` (`10⁶`) | `0.00000872` | `0.00000638` | 21 | 0 (1 hàm, 20 vòng lặp) |
| `1.000.000.000` (`10⁹`) | `0.00000978` | `0.00000516` | 31 | 0 (1 hàm, 30 vòng lặp) |

Phiên bản Python và máy đo: `Python 3.14.6 | Windows 11 (AMD64)`

## 5. So sánh

| Tiêu chí | Giải pháp 1 (`otp_value_v1` — Đệ quy nhị phân) | Giải pháp 2 (`otp_value_v2` — Lặp nhị phân) |
|---|---|---|
| **Thời gian (Big-O)** | `O(log counter)` | `O(log counter)` |
| **Bộ nhớ phụ, kể cả call stack (Big-O)** | `O(log counter)` (31 khung stack tại `10⁹`) | `O(1)` (chỉ vài biến nguyên cố định) |
| **Kết quả đo** | `~9.78 µs` tại `counter = 10⁹` (< 0.00001s) | `~5.16 µs` tại `counter = 10⁹` (nhanh hơn gần gấp đôi) |
| **Dễ đọc, dễ bảo trì** | Ngắn gọn, thể hiện trực tiếp công thức chia để trị | Rất rõ ràng, không phụ thuộc độ sâu ngăn xếp |
| **Phù hợp với bối cảnh** | Chạy tốt nhưng vẫn tốn call stack trên vi xử lý yếu | **Rất phù hợp**: bộ nhớ `O(1)`, không chi phí gọi hàm |

**Giải pháp được chọn và lý do:**
- Chọn **Giải pháp 2 (`otp_value_v2`)** cho `otp_message`.
- **Lý do:** Cả hai giải pháp đều đạt độ phức tạp thời gian `O(log counter)` và xử lý `counter = 10⁹` chỉ trong vài micro-giây, nhưng thiết bị thanh toán tại cửa hàng có phần cứng rất yếu và chạy Python rút gọn. Giải pháp 2 dùng vòng lặp với bộ nhớ phụ **`O(1)`**, tránh hoàn toàn chi phí cấp phát call stack và chạy nhanh hơn thực tế (`~5.16 µs` so với `~9.78 µs` ở `10⁹`).

## 6. Chạy tay (`seed = 3`, `counter = 13`, `mod = 1000`)

| Lời gọi / vòng | Giải pháp 1 (`otp_value_v1`) | Giải pháp 2 (`otp_value_v2`) |
|---|---|---|
| 1 | Gọi `counter = 13` (lẻ) -> gọi `counter = 6` | `exp = 13` (lẻ): `result = (1*3)%1000 = 3`, `base = (3*3)%1000 = 9`, `exp = 6` |
| 2 | Gọi `counter = 6` (chẵn) -> gọi `counter = 3` | `exp = 6` (chẵn): `result = 3`, `base = (9*9)%1000 = 81`, `exp = 3` |
| 3 | Gọi `counter = 3` (lẻ) -> gọi `counter = 1` | `exp = 3` (lẻ): `result = (3*81)%1000 = 243`, `base = (81*81)%1000 = 561`, `exp = 1` |
| 4 | Gọi `counter = 1` (lẻ) -> gọi `counter = 0` | `exp = 1` (lẻ): `result = (243*561)%1000 = 323`, `base = (561*561)%1000 = 721`, `exp = 0` |
| 5 | Điểm dừng `counter = 0` -> trả về `1` | Vòng lặp dừng (`exp == 0`) -> trả về `323` |
| Quay lên `1` | `(1 * 1) % 1000 = 1`; lẻ -> `(1 * 3) % 1000 = 3` (2 phép nhân) | — |
| Quay lên `3` | `(3 * 3) % 1000 = 9`; lẻ -> `(9 * 3) % 1000 = 27` (2 phép nhân) | — |
| Quay lên `6` | `(27 * 27) % 1000 = 729`; chẵn -> trả về `729` (1 phép nhân) | — |
| Quay lên `13` | `(729 * 729) % 1000 = 441`; lẻ -> `(441 * 3) % 1000 = 323` (2 phép nhân) | — |

Tổng số phép nhân: giải pháp 1 **7 phép nhân**, giải pháp 2 **7 phép nhân** (kết quả cuối cùng đều là `323`).
