#!/usr/bin/env python3
# ============================================================
#  Ứng dụng phân tích biểu thức toán học – Phiên bản GUI
#  Thư viện: tkinter (có sẵn trong Python chuẩn)
# ============================================================
import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.tokenizer import tokenize
from src.shunting_yard import infix_to_postfix, _fmt as fmt_tokens
from src.postfix_evaluator import evaluate_postfix
from src.expression_tree import (
    build_tree_from_postfix,
    inorder, preorder, postorder,
    get_tree_lines, get_node_positions,
)
from src.recursive_parser import RecursiveParser


# ── Màu sắc chủ đề ──────────────────────────────────────────
BG         = "#1e1e2e"   # nền chính (tối)
BG2        = "#2a2a3e"   # nền panel
BG3        = "#313145"   # nền input
ACCENT     = "#89b4fa"   # xanh dương nhạt
ACCENT2    = "#cba6f7"   # tím nhạt
GREEN      = "#a6e3a1"   # xanh lá
YELLOW     = "#f9e2af"   # vàng
RED        = "#f38ba8"   # đỏ nhạt
TEXT       = "#cdd6f4"   # chữ chính
TEXT_DIM   = "#6c7086"   # chữ mờ
BORDER     = "#45475a"   # viền
NODE_FILL  = "#313145"
NODE_OP    = "#89b4fa"
NODE_NUM   = "#a6e3a1"
NODE_TEXT  = "#000000"
EDGE_COLOR = "#585b70"


def fmt_result(value: float) -> str:
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    return f"{value:.8g}"


# ── Widget Text có scroll ────────────────────────────────────

class ScrolledText(tk.Frame):
    def __init__(self, master, **kw):
        bg = kw.pop("bg", BG2)
        super().__init__(master, bg=bg)
        self.text = tk.Text(
            self,
            wrap=tk.WORD,
            bg=bg,
            fg=TEXT,
            insertbackground=TEXT,
            relief=tk.FLAT,
            padx=10, pady=10,
            **kw,
        )
        sb = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=sb.set)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def clear(self):
        self.text.configure(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)

    def append(self, text: str, tag: str = "normal"):
        self.text.configure(state=tk.NORMAL)
        self.text.insert(tk.END, text, tag)

    def done(self):
        self.text.configure(state=tk.DISABLED)


# ── Canvas cây biểu thức ─────────────────────────────────────

class TreeCanvas(tk.Canvas):
    RADIUS = 22
    H_GAP  = 54
    V_GAP  = 64
    PAD    = 40

    def draw(self, root):
        self.delete("all")
        if root is None:
            return

        positions = get_node_positions(root)
        if not positions:
            return

        # Scale x, y → pixel
        max_x = max(p[0] for p in positions) if positions else 0
        max_y = max(p[1] for p in positions) if positions else 0

        w = max(self.winfo_width(), 600)
        h = max(self.winfo_height(), 400)

        # Tính kích thước canvas cần thiết
        canvas_w = (max_x + 1) * self.H_GAP + self.PAD * 2
        canvas_h = (max_y + 1) * self.V_GAP + self.PAD * 2
        self.configure(scrollregion=(0, 0, max(canvas_w, w), max(canvas_h, h)))

        r = self.RADIUS
        pos_map: dict = {}  # node_id → (cx, cy)
        for (xi, yi, val, nid, lid, rid) in positions:
            cx = xi * self.H_GAP + self.PAD + r
            cy = yi * self.V_GAP + self.PAD + r
            pos_map[nid] = (cx, cy)

        # Vẽ cạnh trước
        for (xi, yi, val, nid, lid, rid) in positions:
            cx, cy = pos_map[nid]
            if lid and lid in pos_map:
                lx, ly = pos_map[lid]
                self.create_line(cx, cy, lx, ly, fill=EDGE_COLOR, width=2)
            if rid and rid in pos_map:
                rx, ry = pos_map[rid]
                self.create_line(cx, cy, rx, ry, fill=EDGE_COLOR, width=2)

        # Vẽ nút
        for (xi, yi, val, nid, lid, rid) in positions:
            cx, cy = pos_map[nid]
            is_op = isinstance(val, str)
            fill = NODE_OP if is_op else NODE_NUM
            self.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                fill=fill, outline=BORDER, width=2
            )
            label = str(val) if not isinstance(val, float) else (
                str(int(val)) if val == int(val) else f"{val:.4g}"
            )
            self.create_text(
                cx, cy,
                text=label,
                fill=NODE_TEXT,
                font=("Consolas", 12, "bold"),
            )


# ── Cửa sổ chính ────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Phân tích Biểu thức Toán học  |  Stack & Đệ quy")
        self.geometry("960x680")
        self.configure(bg=BG)
        self.minsize(800, 560)

        self._setup_styles()
        self._build_header()
        self._build_input()
        self._build_notebook()
        self._build_statusbar()

    # ── Styles ──────────────────────────────────────────────

    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TNotebook",       background=BG,  borderwidth=0)
        s.configure("TNotebook.Tab",   background=BG2, foreground=TEXT_DIM,
                    padding=[14, 6],   font=("Segoe UI", 10))
        s.map("TNotebook.Tab",
              background=[("selected", BG3)],
              foreground=[("selected", GREEN)])
        s.configure("TScrollbar",      background=BG2, troughcolor=BG,
                    borderwidth=0,     arrowsize=14)
        s.configure("Vertical.TScrollbar", background=BG2)

    # ── Header ──────────────────────────────────────────────

    def _build_header(self):
        frm = tk.Frame(self, bg=BG, pady=10)
        frm.pack(fill=tk.X, padx=20)
        tk.Label(
            frm,
            text="Ứng dụng Đệ quy & Stack trong Phân tích Biểu thức Toán học",
            bg=BG, fg=ACCENT,
            font=("Segoe UI", 14, "bold"),
        ).pack(side=tk.LEFT)

    # ── Input area ──────────────────────────────────────────

    def _build_input(self):
        frm = tk.Frame(self, bg=BG, pady=4)
        frm.pack(fill=tk.X, padx=20, pady=(0, 8))

        tk.Label(frm, text="Biểu thức:", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11)).pack(side=tk.LEFT)

        self._expr_var = tk.StringVar()
        self._entry = tk.Entry(
            frm,
            textvariable=self._expr_var,
            bg=BG3, fg=TEXT,
            insertbackground=TEXT,
            relief=tk.FLAT,
            font=("Consolas", 13),
            width=40,
        )
        self._entry.pack(side=tk.LEFT, padx=(8, 10), ipady=6)
        self._entry.bind("<Return>", lambda _: self._analyze())

        tk.Button(
            frm,
            text="  Phân tích  ",
            command=self._analyze,
            bg=ACCENT, fg=BG,
            activebackground=ACCENT2, activeforeground=BG,
            relief=tk.FLAT,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

        tk.Button(
            frm,
            text=" Xóa ",
            command=self._clear,
            bg=BG3, fg=TEXT_DIM,
            activebackground=BORDER, activeforeground=TEXT,
            relief=tk.FLAT,
            font=("Segoe UI", 10),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=6)

        # Gợi ý
        tk.Label(
            frm,
            text="Ví dụ: 3+5*2    (10-4)/(1+2)    2^3+4*(5-1)",
            bg=BG, fg=TEXT_DIM,
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=12)

    # ── Notebook (tabs) ──────────────────────────────────────

    def _build_notebook(self):
        self._nb = ttk.Notebook(self)
        self._nb.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 4))

        mono = ("Consolas", 10)

        # Tab 1 – Tokenizer
        f1 = tk.Frame(self._nb, bg=BG2)
        self._nb.add(f1, text=" 1. Token ")
        self._st_token = ScrolledText(f1, font=mono, height=6)
        self._st_token.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._st_token.text.tag_config("head",   foreground=ACCENT,  font=("Consolas", 10, "bold"))
        self._st_token.text.tag_config("num",    foreground=GREEN)
        self._st_token.text.tag_config("op",     foreground=YELLOW)
        self._st_token.text.tag_config("dim",    foreground=TEXT_DIM)

        # Tab 2 – Shunting-Yard
        f2 = tk.Frame(self._nb, bg=BG2)
        self._nb.add(f2, text=" 2. Infix→Postfix ")
        self._st_sy = ScrolledText(f2, font=mono, height=6)
        self._st_sy.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._st_sy.text.tag_config("head",   foreground=ACCENT,  font=("Consolas", 10, "bold"))
        self._st_sy.text.tag_config("result", foreground=ACCENT2, font=("Consolas", 10, "bold"))

        # Tab 3 – Postfix Evaluator
        f3 = tk.Frame(self._nb, bg=BG2)
        self._nb.add(f3, text=" 3. Tính Postfix ")
        self._st_eval = ScrolledText(f3, font=mono, height=6)
        self._st_eval.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._st_eval.text.tag_config("head",   foreground=ACCENT,  font=("Consolas", 10, "bold"))
        self._st_eval.text.tag_config("result", foreground=GREEN,   font=("Consolas", 11, "bold"))

        # Tab 4 – Cây biểu thức (ASCII + Canvas)
        f4 = tk.Frame(self._nb, bg=BG2)
        self._nb.add(f4, text=" 4. Cây biểu thức ")

        top4 = tk.Frame(f4, bg=BG2)
        top4.pack(fill=tk.X, padx=4, pady=4)
        self._st_tree = ScrolledText(top4, font=mono, height=8, bg=BG2)
        self._st_tree.pack(fill=tk.X)
        self._st_tree.text.tag_config("head",  foreground=ACCENT, font=("Consolas", 10, "bold"))
        self._st_tree.text.tag_config("trav",  foreground=GREEN)
        self._st_tree.text.tag_config("label", foreground=ACCENT2)

        bot4 = tk.Frame(f4, bg=BG, relief=tk.FLAT)
        bot4.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))
        tk.Label(bot4, text="Đồ thị cây:", bg=BG, fg=TEXT_DIM,
                 font=("Segoe UI", 9)).pack(anchor=tk.W, padx=6, pady=2)

        canvas_frame = tk.Frame(bot4, bg=BG)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self._tree_canvas = TreeCanvas(
            canvas_frame,
            bg=BG, relief=tk.FLAT, highlightthickness=0,
        )
        hbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL,
                             command=self._tree_canvas.xview)
        vbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL,
                             command=self._tree_canvas.yview)
        self._tree_canvas.configure(xscrollcommand=hbar.set,
                                    yscrollcommand=vbar.set)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        hbar.pack(side=tk.BOTTOM, fill=tk.X)
        self._tree_canvas.pack(fill=tk.BOTH, expand=True)

        # Tab 5 – Recursive Parser
        f5 = tk.Frame(self._nb, bg=BG2)
        self._nb.add(f5, text=" 5. Đệ quy ")
        self._st_rec = ScrolledText(f5, font=mono, height=6)
        self._st_rec.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self._st_rec.text.tag_config("head",   foreground=ACCENT,  font=("Consolas", 10, "bold"))
        self._st_rec.text.tag_config("result", foreground=GREEN,   font=("Consolas", 11, "bold"))
        self._st_rec.text.tag_config("step",   foreground=YELLOW)

    # ── Status bar ──────────────────────────────────────────

    def _build_statusbar(self):
        self._status_var = tk.StringVar(value="Sẵn sàng – nhập biểu thức và nhấn Enter hoặc 'Phân tích'")
        bar = tk.Label(
            self,
            textvariable=self._status_var,
            bg=BG2, fg=TEXT_DIM,
            font=("Segoe UI", 9),
            anchor=tk.W, padx=12, pady=4,
        )
        bar.pack(fill=tk.X, side=tk.BOTTOM)

    # ── Phân tích ────────────────────────────────────────────

    def _analyze(self):
        expression = self._expr_var.get().strip()
        if not expression:
            return

        try:
            self._run_all(expression)
            self._status_var.set(f"✓  Phân tích thành công: {expression}")
        except ZeroDivisionError as e:
            messagebox.showerror("Lỗi tính toán", str(e))
            self._status_var.set(f"✗  Lỗi: {e}")
        except ValueError as e:
            messagebox.showerror("Lỗi biểu thức", str(e))
            self._status_var.set(f"✗  Lỗi: {e}")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
            self._status_var.set(f"✗  {e}")

    def _clear(self):
        self._expr_var.set("")
        for st in (self._st_token, self._st_sy, self._st_eval,
                   self._st_tree, self._st_rec):
            st.clear()
            st.done()
        self._tree_canvas.delete("all")
        self._status_var.set("Đã xóa – nhập biểu thức mới")
        self._entry.focus_set()

    def _run_all(self, expression: str):
        # ── 1. Tokenize ─────────────────────────────────────
        tokens = tokenize(expression)
        self._fill_token_tab(expression, tokens)

        # ── 2. Infix → Postfix ───────────────────────────────
        postfix, sy_steps = infix_to_postfix(tokens)
        self._fill_sy_tab(sy_steps, postfix)

        # ── 3. Evaluate Postfix ──────────────────────────────
        result_stack, eval_steps = evaluate_postfix(postfix)
        self._fill_eval_tab(eval_steps, result_stack)

        # ── 4. Expression Tree ───────────────────────────────
        root = build_tree_from_postfix(postfix)
        self._fill_tree_tab(root)

        # ── 5. Recursive Parser ──────────────────────────────
        parser = RecursiveParser(list(tokens))
        result_rec = parser.parse()
        self._fill_rec_tab(parser.steps, result_rec)

    # ── Điền nội dung từng tab ───────────────────────────────

    def _fill_token_tab(self, expression: str, tokens: list):
        st = self._st_token
        st.clear()
        st.append("■  PHÂN TÁCH TOKEN\n\n", "head")
        st.append(f"  Biểu thức   :  {expression}\n\n")
        st.append("  Token       :  ")
        for t in tokens:
            if isinstance(t, (int, float)):
                st.append(f"{t:g} ", "num")
            else:
                st.append(f"'{t}' ", "op")
        st.append(f"\n\n  Tổng số token: {len(tokens)}\n", "dim")
        st.done()

    def _fill_sy_tab(self, steps: list, postfix: list):
        st = self._st_sy
        st.clear()
        st.append("■  INFIX → POSTFIX  (Thuật toán Shunting-Yard, dùng Stack)\n\n", "head")
        st.append("  Quá trình thực hiện:\n")
        for s in steps[:-1]:          # bỏ dòng "[Xong]"
            st.append(s + "\n")
        st.append(f"\n  Biểu thức Postfix :  {fmt_tokens(postfix)}\n", "result")
        st.done()

    def _fill_eval_tab(self, steps: list, result: float):
        st = self._st_eval
        st.clear()
        st.append("■  TÍNH GIÁ TRỊ POSTFIX  (dùng Stack)\n\n", "head")
        st.append("  Quá trình thực hiện:\n")
        for s in steps:
            st.append(s + "\n")
        st.append(f"\n  Kết quả  →  {fmt_result(result)}\n", "result")
        st.done()

    def _fill_tree_tab(self, root):
        st = self._st_tree
        st.clear()
        st.append("■  CÂY BIỂU THỨC  (duyệt bằng đệ quy)\n\n", "head")
        st.append("  ASCII:\n")
        for line in get_tree_lines(root):
            st.append("    " + line + "\n")
        st.append("\n")
        st.append("  Inorder   (trung thứ tự – Infix)   :  ", "label")
        st.append(inorder(root) + "\n", "trav")
        st.append("  Preorder  (tiền thứ tự  – Prefix)  :  ", "label")
        st.append(preorder(root) + "\n", "trav")
        st.append("  Postorder (hậu thứ tự   – Postfix) :  ", "label")
        st.append(postorder(root) + "\n", "trav")
        st.done()

        # Vẽ cây lên Canvas
        self.update_idletasks()
        self._tree_canvas.draw(root)

    def _fill_rec_tab(self, steps: list, result: float):
        st = self._st_rec
        st.clear()
        st.append("■  TÍNH GIÁ TRỊ BẰNG ĐỆ QUY  (Recursive Descent Parser)\n\n", "head")
        st.append("  Gọi đệ quy theo ngữ pháp:\n")
        st.append("    expr → term ((+|-) term)*\n", "step")
        st.append("    term → power ((*|/) power)*\n", "step")
        st.append("    power → unary (^ power)?\n", "step")
        st.append("    primary → NUMBER | '(' expr ')'\n\n", "step")
        if steps:
            st.append("  Các bước tính:\n")
            for s in steps:
                st.append(s + "\n", "step")
        else:
            st.append("  (Biểu thức đơn giản – tính trực tiếp)\n")
        st.append(f"\n  Kết quả  →  {fmt_result(result)}\n", "result")
        st.done()


# ── Entry point ──────────────────────────────────────────────

def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
