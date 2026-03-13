# ============================================================
# Postfix Evaluator – Tính giá trị biểu thức hậu tố (Postfix)
# Sử dụng Stack
# ============================================================
from __future__ import annotations
from src.stack import Stack


def evaluate_postfix(postfix_tokens: list) -> tuple[float, list[str]]:
    """
    Tính giá trị biểu thức ở dạng Postfix bằng Stack.

    Trả về:
        (result, steps) – kết quả và danh sách chuỗi mô tả từng bước.

    Raises:
        ValueError      : Biểu thức không hợp lệ.
        ZeroDivisionError: Chia cho 0.
    """
    stack = Stack()
    steps: list[str] = []

    for token in postfix_tokens:

        # ── Số: đẩy vào stack ──────────────────────────────
        if isinstance(token, (int, float)):
            stack.push(token)
            steps.append(f"  Push {token:g}              → stack: {stack}")

        # ── Toán tử: lấy 2 phần tử, tính, đẩy kết quả ─────
        else:
            if stack.size() < 2:
                raise ValueError(
                    f"Biểu thức Postfix không hợp lệ (thiếu toán hạng cho '{token}')"
                )
            b = stack.pop()   # toán hạng phải (lấy ra sau)
            a = stack.pop()   # toán hạng trái (lấy ra trước)

            result = _apply(token, a, b)
            stack.push(result)
            steps.append(
                f"  Pop {_fmt(a)} {token} {_fmt(b)} = {_fmt(result)}"
                f"  → stack: {stack}"
            )

    if stack.size() != 1:
        raise ValueError("Biểu thức Postfix không hợp lệ (còn nhiều toán hạng trong stack)")

    return stack.pop(), steps


def _apply(op: str, a: float, b: float) -> float:
    """Thực hiện phép tính."""
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/':
        if b == 0:
            raise ZeroDivisionError("Lỗi: Chia cho 0")
        return a / b
    if op == '^':
        return a ** b
    raise ValueError(f"Toán tử không xác định: '{op}'")


def _fmt(value) -> str:
    """Định dạng số: bỏ phần thập phân nếu là số nguyên."""
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)
