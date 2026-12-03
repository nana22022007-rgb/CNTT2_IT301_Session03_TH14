"""Sinh mã xác thực theo bộ đếm cho thiết bị thanh toán MoMo tại cửa hàng (mô hình đơn giản hóa)."""


def otp_value_v1(seed, counter, mod):
    """Giải pháp 1: Lũy thừa nhị phân bằng đệ quy (chia để trị).

    Ý tưởng: chuẩn hóa base = seed % mod; chia đôi số mũ mỗi bước để tính
    half = base^(counter // 2) % mod rồi bình phương lấy dư, nếu lẻ nhân thêm base.
    Độ phức tạp: thời gian O(log counter), không gian call stack O(log counter).
    """
    if mod == 1:
        return 0
    if counter == 0:
        return 1

    base = seed % mod
    half = otp_value_v1(base, counter // 2, mod)
    squared = (half * half) % mod
    if counter % 2 == 0:
        return squared
    return (squared * base) % mod


def otp_value_v2(seed, counter, mod):
    """Giải pháp 2: Lũy thừa nhị phân bằng vòng lặp (iterative).

    Ý tưởng: duyệt từng bit của counter từ thấp lên cao; khi bit lẻ thì nhân dồn
    vào result, mỗi vòng bình phương base và chia đôi counter, luôn giữ phần dư % mod.
    Độ phức tạp: thời gian O(log counter), bộ nhớ phụ O(1).
    """
    if mod == 1:
        return 0

    result = 1
    base = seed % mod
    exp = counter
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp //= 2
    return result


def otp_message(seed, counter, mod):
    """Mã hiển thị 6 chữ số trên thiết bị, dùng giải pháp lặp O(1) bộ nhớ (otp_value_v2).

    Độ phức tạp: thời gian O(log counter), bộ nhớ phụ O(1).
    """
    if isinstance(counter, bool) or not isinstance(counter, int) or counter < 0:
        return "Bộ đếm không hợp lệ."
    if isinstance(mod, bool) or not isinstance(mod, int) or mod < 1 or mod > 1000000:
        return "Cấu hình thiết bị không hợp lệ."

    value = otp_value_v2(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {value:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983))
