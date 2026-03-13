# ============================================================
# Recursive Descent Parser – Tính giá trị biểu thức bằng đệ quy
# Ngữ pháp (Grammar):
#
#   expr    := term   (('+' | '-') term)*
#   term    := power  (('*' | '/') power)*
#   power   := unary  ('^' power)?          ← kết hợp phải
#   unary   := ('-' | '+')? primary
#   primary := NUMBER | '(' expr ')'
# ============================================================
from __future__ import annotations


class RecursiveParser:
    """
    Phân tích cú pháp đệ quy (Recursive Descent Parser).

    Sau khi gọi parse(), các bước tính toán được lưu trong
    thuộc tính `steps`.
    """

    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0
        self.steps: list[str] = []

    # ── Giao diện công khai ─────────────────────────────────

    def parse(self) -> float:
        """Phân tích và trả về kết quả của biểu thức."""
        result = self._parse_expr()
        if self._current() is not None:
            raise ValueError(
                f"Token không mong đợi: '{self._current()}' tại vị trí {self.pos}"
            )
        return result

    # ── Các hàm đệ quy ──────────────────────────────────────

    def _parse_expr(self) -> float:
        """expr := term (('+' | '-') term)*"""
        left = self._parse_term()

        while self._current() in ('+', '-'):
            op = self._consume()
            right = self._parse_term()
            old = left
            left = left + right if op == '+' else left - right
            self.steps.append(
                f"  expr  : {_fmt(old)} {op} {_fmt(right)} = {_fmt(left)}"
            )

        return left

    def _parse_term(self) -> float:
        """term := power (('*' | '/') power)*"""
        left = self._parse_power()

        while self._current() in ('*', '/'):
            op = self._consume()
            right = self._parse_power()
            old = left
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Lỗi: Chia cho 0")
                left = left / right
            self.steps.append(
                f"  term  : {_fmt(old)} {op} {_fmt(right)} = {_fmt(left)}"
            )

        return left

    def _parse_power(self) -> float:
        """power := unary ('^' power)?   (kết hợp phải)"""
        base = self._parse_unary()

        if self._current() == '^':
            self._consume()
            exp = self._parse_power()   # gọi đệ quy → kết hợp phải
            result = base ** exp
            self.steps.append(
                f"  power : {_fmt(base)} ^ {_fmt(exp)} = {_fmt(result)}"
            )
            return result

        return base

    def _parse_unary(self) -> float:
        """unary := ('-' | '+')? primary"""
        if self._current() == '-':
            self._consume()
            val = self._parse_primary()
            result = -val
            self.steps.append(f"  unary : -{_fmt(val)} = {_fmt(result)}")
            return result
        if self._current() == '+':
            self._consume()
        return self._parse_primary()

    def _parse_primary(self) -> float:
        """primary := NUMBER | '(' expr ')'"""
        token = self._current()

        # Số
        if isinstance(token, (int, float)):
            self._consume()
            return float(token)

        # Biểu thức trong ngoặc
        if token == '(':
            self._consume()          # bỏ '('
            val = self._parse_expr()
            if self._current() != ')':
                raise ValueError("Thiếu dấu ')' đóng ngoặc")
            self._consume()          # bỏ ')'
            return val

        if token is None:
            raise ValueError("Biểu thức kết thúc đột ngột – thiếu toán hạng")

        raise ValueError(f"Token không hợp lệ: '{token}'")

    # ── Trợ giúp ────────────────────────────────────────────

    def _current(self):
        """Trả về token hiện tại (hoặc None nếu hết)."""
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _consume(self):
        """Đọc và tiến vị trí."""
        token = self._current()
        self.pos += 1
        return token


# ── Hàm tiện ích ────────────────────────────────────────────

def _fmt(value: float) -> str:
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)
