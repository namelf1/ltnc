#!/usr/bin/env python3
# ============================================================
#  Ứng dụng phân tích biểu thức toán học – Phiên bản Console
#  Đề tài: Ứng dụng đệ quy và Stack trong phân tích biểu thức
# ============================================================
import sys
import os

# Đảm bảo import được package src/
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Hỗ trợ tiếng Việt trên Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stdin.encoding != "utf-8":
    try:
        sys.stdin.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

from src.tokenizer import tokenize
from src.shunting_yard import infix_to_postfix, _fmt as fmt_tokens
from src.postfix_evaluator import evaluate_postfix
from src.expression_tree import (
    build_tree_from_postfix,
    inorder, preorder, postorder,
    get_tree_lines,
)
from src.recursive_parser import RecursiveParser


# ── Hằng giao diện ──────────────────────────────────────────
WIDTH = 62
SEP   = "=" * WIDTH
SEP2  = "-" * WIDTH


# ── Hàm tiện ích in ─────────────────────────────────────────

def section(title: str) -> None:
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


def subsection(title: str) -> None:
    print(f"\n  {SEP2}")
    print(f"  {title}")
    print(f"  {SEP2}")


def fmt_result(value: float) -> str:
    """Hiển thị kết quả: bỏ .0 nếu là số nguyên."""
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return f"{value:.8g}"


# ── Xử lý một biểu thức ─────────────────────────────────────

def process(expression: str) -> None:
    # ── 1. Tokenize ─────────────────────────────────────────
    section("BƯỚC 1 – PHÂN TÁCH TOKEN (TOKENIZER)")
    tokens = tokenize(expression)
    print(f"  Biểu thức nhập : {expression}")
    print(f"  Danh sách token: {tokens}")

    # ── 2. Infix → Postfix ───────────────────────────────────
    section("BƯỚC 2 – CHUYỂN INFIX → POSTFIX  (Thuật toán Shunting-Yard, dùng Stack)")
    postfix, sy_steps = infix_to_postfix(tokens)
    print("  Quá trình thực hiện:")
    for s in sy_steps:
        print(s)
    print(f"\n  Biểu thức Postfix : {fmt_tokens(postfix)}")

    # ── 3. Tính Postfix bằng Stack ───────────────────────────
    section("BƯỚC 3 – TÍNH GIÁ TRỊ POSTFIX  (dùng Stack)")
    result_stack, eval_steps = evaluate_postfix(postfix)
    print("  Quá trình thực hiện:")
    for s in eval_steps:
        print(s)
    print(f"\n  Kết quả (Stack)   : {fmt_result(result_stack)}")

    # ── 4. Cây biểu thức ────────────────────────────────────
    section("BƯỚC 4 – CÂY BIỂU THỨC  (Expression Tree, duyệt bằng đệ quy)")
    root = build_tree_from_postfix(postfix)

    print("  Hình dạng cây (nhánh phải = trên, nhánh trái = dưới):")
    for line in get_tree_lines(root):
        print("    " + line)

    subsection("Duyệt cây bằng đệ quy")
    print(f"  Inorder   (trung thứ tự – Infix)  : {inorder(root)}")
    print(f"  Preorder  (tiền thứ tự  – Prefix) : {preorder(root)}")
    print(f"  Postorder (hậu thứ tự   – Postfix): {postorder(root)}")

    # ── 5. Recursive Descent Parser ─────────────────────────
    section("BƯỚC 5 – TÍNH GIÁ TRỊ BẰNG ĐỆ QUY  (Recursive Descent Parser)")
    parser = RecursiveParser(list(tokens))
    result_rec = parser.parse()

    if parser.steps:
        print("  Quá trình tính (theo thứ tự đệ quy):")
        for s in parser.steps:
            print(s)
    else:
        print("  (biểu thức đơn giản – tính trực tiếp)")

    print(f"\n  Kết quả (Đệ quy)  : {fmt_result(result_rec)}")

    # ── Tổng kết ────────────────────────────────────────────
    section("KẾT QUẢ CUỐI CÙNG")
    print(f"  Biểu thức nhập   : {expression}")
    print(f"  Dạng Postfix      : {fmt_tokens(postfix)}")
    print(f"  Kết quả (Stack)   : {fmt_result(result_stack)}")
    print(f"  Kết quả (Đệ quy)  : {fmt_result(result_rec)}")


# ── Vòng lặp chính ──────────────────────────────────────────

def main() -> None:
    print(SEP)
    print("   ỨNG DỤNG ĐỆ QUY VÀ STACK TRONG PHÂN TÍCH")
    print("          BIỂU THỨC TOÁN HỌC")
    print(SEP)
    print()
    print("  Toán tử hỗ trợ : + - * / ^ và dấu ngoặc ( )")
    print("  Ví dụ           : 3 + 5 * 2")
    print("                    (10 - 4) / (1 + 2)")
    print("                    2 ^ 3 + 4 * (5 - 1)")
    print("  Nhập 'q' để thoát chương trình")

    while True:
        print()
        try:
            expression = input("  Nhập biểu thức: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Tạm biệt!")
            break

        if expression.lower() in ('q', 'quit', 'exit'):
            print("  Tạm biệt!")
            break

        if not expression:
            continue

        try:
            process(expression)
        except ZeroDivisionError as e:
            print(f"\n  [LỖI] {e}")
        except ValueError as e:
            print(f"\n  [LỖI] {e}")
        except Exception as e:
            print(f"\n  [LỖI KHÔNG XÁC ĐỊNH] {e}")


if __name__ == "__main__":
    main()
