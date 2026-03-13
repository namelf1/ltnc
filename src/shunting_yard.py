# ============================================================
# Shunting-Yard – Chuyển đổi Infix → Postfix (Hậu tố)
# Thuật toán của Edsger W. Dijkstra
# ============================================================
from __future__ import annotations
from src.stack import Stack

# Độ ưu tiên toán tử
PRECEDENCE: dict[str, int] = {
    '+': 1,
    '-': 1,
    '*': 2,
    '/': 2,
    '^': 3,
}

# Kết hợp phải (right-associative)
RIGHT_ASSOCIATIVE: set[str] = {'^'}


def _is_operator(token) -> bool:
    return isinstance(token, str) and token in PRECEDENCE


def infix_to_postfix(tokens: list) -> tuple[list, list[str]]:
    """
    Chuyển danh sách token từ dạng Infix sang Postfix.

    Trả về:
        (postfix_tokens, steps)  – danh sách token hậu tố và
        danh sách chuỗi mô tả từng bước thực hiện.

    Raises:
        ValueError: Khi dấu ngoặc không khớp.
    """
    output: list = []
    op_stack = Stack()
    steps: list[str] = []

    for token in tokens:

        # ── Số ──────────────────────────────────────────────
        if isinstance(token, (int, float)):
            output.append(token)
            steps.append(
                f"  Số {token:g}    → output : {_fmt(output)}"
                f"   | stack: {op_stack}"
            )

        # ── Dấu ngoặc mở ────────────────────────────────────
        elif token == '(':
            op_stack.push(token)
            steps.append(
                f"  '('         → output : {_fmt(output)}"
                f"   | stack: {op_stack}"
            )

        # ── Dấu ngoặc đóng ──────────────────────────────────
        elif token == ')':
            while not op_stack.is_empty() and op_stack.peek() != '(':
                op = op_stack.pop()
                output.append(op)
            if op_stack.is_empty():
                raise ValueError("Dấu ngoặc không khớp: thiếu '(' tương ứng")
            op_stack.pop()  # Bỏ '(' khỏi stack
            steps.append(
                f"  ')'         → output : {_fmt(output)}"
                f"   | stack: {op_stack}"
            )

        # ── Toán tử ──────────────────────────────────────────
        elif _is_operator(token):
            while (
                not op_stack.is_empty()
                and op_stack.peek() != '('
                and _is_operator(op_stack.peek())
                and (
                    PRECEDENCE[op_stack.peek()] > PRECEDENCE[token]
                    or (
                        PRECEDENCE[op_stack.peek()] == PRECEDENCE[token]
                        and token not in RIGHT_ASSOCIATIVE
                    )
                )
            ):
                op = op_stack.pop()
                output.append(op)
            op_stack.push(token)
            steps.append(
                f"  '{token}'           → output : {_fmt(output)}"
                f"   | stack: {op_stack}"
            )

    # ── Đẩy toán tử còn lại trong stack ra output ───────────
    while not op_stack.is_empty():
        op = op_stack.pop()
        if op == '(':
            raise ValueError("Dấu ngoặc không khớp: thiếu ')' tương ứng")
        output.append(op)

    steps.append(f"  [Xong] Postfix: {_fmt(output)}")
    return output, steps


def _fmt(tokens: list) -> str:
    """Định dạng danh sách token thành chuỗi đẹp."""
    return " ".join(f"{t:g}" if isinstance(t, float) else str(t) for t in tokens)
