# ============================================================
# Expression Tree – Cây biểu thức
# Xây dựng từ dạng Postfix, duyệt cây bằng đệ quy
# ============================================================
from __future__ import annotations
from src.stack import Stack


# ── Nút của cây ────────────────────────────────────────────

class TreeNode:
    """Nút trong cây biểu thức."""

    def __init__(self, value):
        self.value = value
        self.left: TreeNode | None = None
        self.right: TreeNode | None = None

    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


# ── Xây dựng cây từ Postfix ─────────────────────────────────

def build_tree_from_postfix(postfix_tokens: list) -> TreeNode:
    """
    Xây dựng cây biểu thức từ danh sách token Postfix.

    Sử dụng Stack: với mỗi toán tử, lấy 2 nút con từ stack
    rồi đẩy nút mới vào.
    """
    stack = Stack()
    OPERATORS = set('+-*/^')

    for token in postfix_tokens:
        node = TreeNode(token)
        if isinstance(token, str) and token in OPERATORS:
            if stack.size() < 2:
                raise ValueError("Postfix không hợp lệ khi xây dựng cây")
            node.right = stack.pop()   # toán hạng phải
            node.left = stack.pop()    # toán hạng trái
        stack.push(node)

    if stack.size() != 1:
        raise ValueError("Postfix không hợp lệ khi xây dựng cây")

    return stack.pop()


# ── Duyệt cây bằng đệ quy ───────────────────────────────────

def inorder(node: TreeNode | None) -> str:
    """
    Duyệt trung thứ tự (Left → Root → Right) – cho biểu thức Infix.
    Tự động thêm ngoặc cho biểu thức con.
    """
    if node is None:
        return ""
    if node.is_leaf():
        val = node.value
        return f"{val:g}" if isinstance(val, float) else str(val)
    left_str = inorder(node.left)
    right_str = inorder(node.right)
    return f"({left_str} {node.value} {right_str})"


def preorder(node: TreeNode | None) -> str:
    """
    Duyệt tiền thứ tự (Root → Left → Right) – cho biểu thức Prefix.
    """
    if node is None:
        return ""
    parts = [str(node.value)]
    if node.left:
        parts.append(preorder(node.left))
    if node.right:
        parts.append(preorder(node.right))
    return " ".join(parts)


def postorder(node: TreeNode | None) -> str:
    """
    Duyệt hậu thứ tự (Left → Right → Root) – cho biểu thức Postfix.
    """
    if node is None:
        return ""
    parts = []
    if node.left:
        parts.append(postorder(node.left))
    if node.right:
        parts.append(postorder(node.right))
    parts.append(str(node.value))
    return " ".join(parts)


# ── Hiển thị cây dạng ASCII ─────────────────────────────────

def get_tree_lines(root: TreeNode | None) -> list[str]:
    """
    Trả về danh sách dòng hiển thị cây biểu thức dạng ASCII.
    Cây xoay 90° ngược chiều kim đồng hồ:
        nhánh phải → trên cùng
        gốc         → giữa
        nhánh trái  → dưới cùng
    """
    if root is None:
        return ["(cây rỗng)"]

    lines: list[str] = []

    if root.right:
        lines.extend(_build_lines(root.right, "    ", False))
    lines.append(_fmt_val(root.value))
    if root.left:
        lines.extend(_build_lines(root.left, "    ", True))

    return lines


def _build_lines(node: TreeNode, prefix: str, is_left: bool) -> list[str]:
    """Đệ quy xây dựng dòng cho cây con."""
    lines: list[str] = []

    connector = "└── " if is_left else "┌── "

    # Nhánh phải (hiển thị phía trên)
    if node.right:
        child_prefix = prefix + ("│   " if is_left else "    ")
        lines.extend(_build_lines(node.right, child_prefix, False))

    lines.append(prefix + connector + _fmt_val(node.value))

    # Nhánh trái (hiển thị phía dưới)
    if node.left:
        child_prefix = prefix + ("    " if is_left else "│   ")
        lines.extend(_build_lines(node.left, child_prefix, True))

    return lines


def _fmt_val(value) -> str:
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


# ── Lấy dữ liệu nút để vẽ GUI ───────────────────────────────

def get_node_positions(root: TreeNode | None) -> list[tuple]:
    """
    Tính tọa độ (x, y, value) cho mỗi nút dùng trong GUI.
    x dựa trên thứ tự duyệt inorder (từ 0),
    y dựa trên chiều sâu (depth).
    Trả về danh sách (x, y, value, node_id, left_id, right_id).
    """
    if root is None:
        return []

    positions: list = []
    counter = [0]

    def _assign(node: TreeNode | None, depth: int):
        if node is None:
            return
        _assign(node.left, depth + 1)
        node._x = counter[0]
        node._y = depth
        counter[0] += 1
        _assign(node.right, depth + 1)

    _assign(root, 0)

    def _collect(node: TreeNode | None):
        if node is None:
            return
        left_id = id(node.left) if node.left else None
        right_id = id(node.right) if node.right else None
        positions.append((node._x, node._y, node.value, id(node), left_id, right_id))
        _collect(node.left)
        _collect(node.right)

    _collect(root)
    return positions
