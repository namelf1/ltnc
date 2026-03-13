# ============================================================
# Tokenizer – Phân tách biểu thức thành danh sách token
# ============================================================
from __future__ import annotations


def tokenize(expression: str) -> list:
    """
    Chuyển chuỗi biểu thức thành danh sách token.

    Ví dụ:
        "3 + 5.0 * (2 - 1)"  →  [3, '+', 5.0, '*', '(', 2, '-', 1, ')']

    Hỗ trợ:
        - Số nguyên và số thực (float)
        - Toán tử: + - * / ^
        - Dấu ngoặc: ( )
        - Khoảng trắng tùy ý

    Raises:
        ValueError: Khi gặp ký tự không hợp lệ.
    """
    tokens: list = []
    i = 0
    n = len(expression)

    while i < n:
        ch = expression[i]

        # Bỏ qua khoảng trắng
        if ch.isspace():
            i += 1
            continue

        # Đọc số (nguyên hoặc thực)
        if ch.isdigit() or ch == '.':
            j = i
            has_dot = False
            while j < n and (expression[j].isdigit() or (expression[j] == '.' and not has_dot)):
                if expression[j] == '.':
                    has_dot = True
                j += 1
            num_str = expression[i:j]
            tokens.append(float(num_str) if has_dot else int(num_str))
            i = j
            continue

        # Toán tử và dấu ngoặc
        if ch in '+-*/^()':
            tokens.append(ch)
            i += 1
            continue

        # Ký tự không hợp lệ
        raise ValueError(f"Ký tự không hợp lệ: '{ch}' tại vị trí {i}")

    if not tokens:
        raise ValueError("Biểu thức rỗng")

    return tokens
