# Ứng dụng Đệ quy và Stack trong Phân tích Biểu thức Toán học

> **Bài tập lớn môn Cấu trúc Dữ liệu & Giải thuật**  
> Ngôn ngữ: Python 3.13 · Thư viện: chỉ dùng thư viện chuẩn

---

## Giới thiệu

Chương trình minh họa cách ứng dụng hai kỹ thuật cốt lõi trong khoa học máy tính — **Ngăn xếp (Stack)** và **Đệ quy (Recursion)** — để phân tích và tính toán các biểu thức toán học tùy ý.

Người dùng nhập một biểu thức như `3 + 5 * (2 - 1)`, chương trình sẽ trình bày **từng bước** xử lý một cách trực quan, giúp hiểu rõ cơ chế hoạt động bên trong.

---

## Tính năng

| Bước | Tính năng | Kỹ thuật sử dụng |
|:----:|-----------|-----------------|
| 1 | **Tokenizer** – phân tách chuỗi thành danh sách token | Phân tích chuỗi |
| 2 | **Shunting-Yard** – chuyển Infix → Postfix | Stack |
| 3 | **Postfix Evaluator** – tính giá trị biểu thức hậu tố | Stack |
| 4 | **Expression Tree** – xây dựng và duyệt cây biểu thức | Stack + Đệ quy |
| 5 | **Recursive Descent Parser** – tính giá trị thuần bằng đệ quy | Đệ quy |

**Toán tử hỗ trợ:** `+`  `-`  `*`  `/`  `^` (lũy thừa) và dấu ngoặc `( )`  
**Toán hạng:** số nguyên và số thực (ví dụ: `3`, `5.5`, `.25`)

---

## Cấu trúc dự án

```
stackproject/
├── src/
│   ├── __init__.py
│   ├── stack.py              # Cấu trúc dữ liệu Stack (LIFO)
│   ├── tokenizer.py          # Phân tách biểu thức → danh sách token
│   ├── shunting_yard.py      # Thuật toán Shunting-Yard (Infix → Postfix)
│   ├── postfix_evaluator.py  # Tính giá trị Postfix bằng Stack
│   ├── expression_tree.py    # Cây biểu thức + duyệt đệ quy + vẽ ASCII
│   └── recursive_parser.py   # Recursive Descent Parser
├── console_app.py            # Phiên bản giao diện Console (terminal)
├── gui_app.py                # Phiên bản giao diện đồ họa (tkinter)
├── run_console.bat           # Launcher: mở console_app trong cửa sổ mới
├── run_gui.bat               # Launcher: mở gui_app
└── README.md
```

---

## Yêu cầu hệ thống

- **Python 3.10+** (khuyến nghị 3.13)
- **Không cần cài thêm thư viện ngoài** – chỉ dùng thư viện chuẩn Python

---

## Cài đặt & Thiết lập môi trường ảo

### 1. Tạo môi trường ảo

```powershell
python -m venv .venv
```

### 2. Kích hoạt môi trường ảo

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (Command Prompt)
.venv\Scripts\activate.bat
```

---

## Cách chạy chương trình

### Phiên bản Console (terminal)

**Chạy ngay trong terminal hiện tại:**

```powershell
python console_app.py
```

**Chạy trong cửa sổ mới (PowerShell):**

```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "& '.venv\Scripts\python.exe' console_app.py"
```

**Chạy trong cửa sổ mới (Command Prompt):**

```powershell
Start-Process cmd -ArgumentList "/k .venv\Scripts\python.exe console_app.py"
```

**Hoặc dùng file launcher có sẵn (xem mục bên dưới):**

```powershell
.\run_console.bat
```

**Giao diện:**

```
==============================================================
   ỨNG DỤNG ĐỆ QUY VÀ STACK TRONG PHÂN TÍCH
          BIỂU THỨC TOÁN HỌC
==============================================================

  Nhập biểu thức: 3 + 5 * 2

==============================================================
  BƯỚC 1 – PHÂN TÁCH TOKEN (TOKENIZER)
==============================================================
  ...

  Nhập 'q' để thoát chương trình
```

---

### Phiên bản GUI (giao diện đồ họa)

```powershell
python gui_app.py
```

Hoặc dùng file launcher:

```powershell
.\run_gui.bat
```

**Giao diện GUI có:**
- Ô nhập biểu thức + nút **Phân tích** (hoặc nhấn `Enter`)
- 5 tab tương ứng 5 bước xử lý
- Tab **Cây biểu thức**: hiển thị ASCII tree + đồ thị cây vẽ trên Canvas
- Dark theme với cú pháp màu sắc rõ ràng

---

## Ví dụ biểu thức

| Biểu thức | Kết quả |
|-----------|---------|
| `3 + 5 * 2` | `13` |
| `(10 - 4) / (1 + 2)` | `2` |
| `2 ^ 3 + 4 * (5 - 1)` | `24` |
| `100 / 5 / 4` | `5` |
| `2 ^ 2 ^ 3` | `256` |
| `(1.5 + 2.5) * 4` | `16` |

---

## Kiến trúc & Thuật toán

### Stack (`src/stack.py`)
Cài đặt thủ công cấu trúc LIFO với các thao tác: `push`, `pop`, `peek`, `is_empty`, `size`.

### Thuật toán Shunting-Yard
Chuyển biểu thức trung tố (Infix) sang hậu tố (Postfix) dựa trên độ ưu tiên toán tử. Sử dụng Stack lưu toán tử tạm thời.

### Cây biểu thức (Expression Tree)
Xây dựng cây nhị phân từ Postfix bằng Stack. Duyệt cây bằng ba phương pháp đệ quy:
- **Inorder** → biểu thức Infix
- **Preorder** → biểu thức Prefix  
- **Postorder** → biểu thức Postfix

### Recursive Descent Parser
Phân tích cú pháp theo ngữ pháp phân cấp độ ưu tiên:
```
expr    → term   (('+' | '-') term)*
term    → power  (('*' | '/') power)*
power   → unary  ('^' power)?
unary   → ('-' | '+')? primary
primary → NUMBER | '(' expr ')'
```

---

## Xử lý lỗi

Chương trình bắt và thông báo các lỗi sau:

| Lỗi | Ví dụ |
|-----|-------|
| Ký tự không hợp lệ | `3 + x` |
| Ngoặc không khớp | `(3 + 5` hoặc `3 + 5)` |
| Chia cho 0 | `5 / 0` |
| Biểu thức rỗng | *(nhập trắng)* |
| Thiếu toán hạng | `3 + * 2` |
