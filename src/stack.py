# ============================================================
# Stack (Ngăn xếp) – cấu trúc dữ liệu LIFO
# ============================================================


class Stack:
    """Cấu trúc dữ liệu Ngăn xếp (LIFO – Last In First Out)."""

    def __init__(self):
        self._data: list = []

    # ── Các thao tác cơ bản ──────────────────────────────────

    def push(self, item) -> None:
        """Đẩy phần tử vào đỉnh stack."""
        self._data.append(item)

    def pop(self):
        """Lấy và trả về phần tử ở đỉnh stack."""
        if self.is_empty():
            raise IndexError("Stack rỗng – không thể pop()")
        return self._data.pop()

    def peek(self):
        """Xem phần tử ở đỉnh stack mà không lấy ra."""
        if self.is_empty():
            raise IndexError("Stack rỗng – không thể peek()")
        return self._data[-1]

    def is_empty(self) -> bool:
        """Kiểm tra stack có rỗng không."""
        return len(self._data) == 0

    def size(self) -> int:
        """Trả về số phần tử trong stack."""
        return len(self._data)

    def clear(self) -> None:
        """Xóa toàn bộ stack."""
        self._data.clear()

    def to_list(self) -> list:
        """Trả về bản sao danh sách nội bộ (đáy → đỉnh)."""
        return list(self._data)

    def __repr__(self) -> str:
        return f"[{' | '.join(str(x) for x in self._data)}] ← đỉnh" if self._data else "[rỗng]"
