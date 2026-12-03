
# -*- coding: utf-8 -*-
"""
نهان‌نگاری متن فارسی - نسخه ویندوز
رابط کاربری: Tkinter
هسته الگوریتم: بدون تغییر
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from decimal import Decimal, getcontext

# =====================================================
# تنظیمات الگوریتم
# =====================================================

getcontext().prec = 30

SPACE = " "
TAB = "\t"

HEADER_LENGTH = 64
LENGTH_BITS = 32
CHECKSUM_BITS = 32
UNICODE_BITS = 21

MAX_UNICODE = 0x10FFFF
MAX_SECRET_LENGTH = 100000
MODULUS = 2 ** 32


# =====================================================
# هسته الگوریتم نهان‌نگاری
# =====================================================

def IsValidUnicode(text):
    if not isinstance(text, str):
        return False

    for char in text:
        code = ord(char)
        if code > MAX_UNICODE or 0xD800 <= code <= 0xDFFF:
            return False

    return True


def NumberToBits(v, width):
    return [
        (v // (2 ** k)) % 2
        for k in range(width - 1, -1, -1)
    ]


def BitsToNumber(B):
    value = 0

    for bit in B:
        value = 2 * value + bit

    return value


def SliceBits(B, first, last):
    return B[first - 1:last]


def ChaosPermutation(n, r, x0):
    if not isinstance(n, int) or n < 1:
        return None

    try:
        r = Decimal(str(r))
        x0 = Decimal(str(x0))

        if not (Decimal("3.57") < r < Decimal("4.0")):
            return None

        if not (Decimal("0") < x0 < Decimal("1")):
            return None

        X = [x0]

        for i in range(1, n):
            X.append(r * X[i - 1] * (1 - X[i - 1]))

        P = list(range(n))
        P.sort(key=lambda i: X[i])

        return [i + 1 for i in P]

    except Exception:
        return None


def ChecksumUnicode(text):
    total = 0

    for i, char in enumerate(text, start=1):
        total = (total + i * ord(char)) % MODULUS

    return total


def EncryptUnicode(secret, r, x0):
    if not IsValidUnicode(secret) or not secret:
        return None

    P = ChaosPermutation(len(secret), r, x0)

    if P is None:
        return None

    return [secret[P[i] - 1] for i in range(len(secret))]


def DecryptUnicode(encrypted, r, x0):
    n = len(encrypted)

    if n == 0:
        return None

    P = ChaosPermutation(n, r, x0)

    if P is None:
        return None

    original = [None] * n

    for i in range(n):
        original[P[i] - 1] = encrypted[i]

    result = "".join(original)

    return result if IsValidUnicode(result) else None


def EmbedText(cover, secret, r, x0):
    if not (isinstance(cover, str) and isinstance(secret, str)):
        return None

    if not cover or not secret:
        return None

    if not IsValidUnicode(cover) or not IsValidUnicode(secret):
        return None

    n = len(secret)

    if n > MAX_SECRET_LENGTH or n >= 2 ** LENGTH_BITS:
        return None

    encrypted = EncryptUnicode(secret, r, x0)

    if encrypted is None:
        return None

    check = ChecksumUnicode(secret)

    bits = (
        NumberToBits(n, LENGTH_BITS)
        + NumberToBits(check, CHECKSUM_BITS)
    )

    for char in encrypted:
        bits.extend(NumberToBits(ord(char), UNICODE_BITS))

    payload = "".join(
        SPACE if bit == 0 else TAB
        for bit in bits
    )

    return cover + payload


def ExtractText(stego, cover, r, x0):
    if not (isinstance(stego, str) and isinstance(cover, str)):
        return None

    if not IsValidUnicode(stego) or not stego.startswith(cover):
        return None

    payload = stego[len(cover):]

    bits = []

    for ch in payload:
        if ch == SPACE:
            bits.append(0)
        elif ch == TAB:
            bits.append(1)
        else:
            return None

    if len(bits) < HEADER_LENGTH:
        return None

    n = BitsToNumber(SliceBits(bits, 1, LENGTH_BITS))

    if n < 1 or n > MAX_SECRET_LENGTH:
        return None

    if len(bits) != HEADER_LENGTH + UNICODE_BITS * n:
        return None

    check = BitsToNumber(SliceBits(bits, 33, 64))

    encrypted = []

    for i in range(n):
        first = HEADER_LENGTH + UNICODE_BITS * i + 1

        code = BitsToNumber(
            SliceBits(bits, first, first + UNICODE_BITS - 1)
        )

        if code > MAX_UNICODE or 0xD800 <= code <= 0xDFFF:
            return None

        encrypted.append(chr(code))

    recovered = DecryptUnicode(encrypted, r, x0)

    if recovered is None:
        return None

    if ChecksumUnicode(recovered) != check:
        return None

    return recovered


def CheckParameters(r, x0):
    try:
        r = Decimal(str(r))
        x0 = Decimal(str(x0))

        return (
            Decimal("3.57") < r < Decimal("4.0")
            and Decimal("0") < x0 < Decimal("1")
        )

    except Exception:
        return False


# =====================================================
# رابط کاربری ویندوز با Tkinter
# =====================================================

class StegoApp:

    def __init__(self, root):
        self.root = root

        self.root.title("نهان‌نگاری متن فارسی")
        self.root.geometry("850x700")
        self.root.minsize(600, 500)

        self.root.configure(bg="#f0f2f5")

        self.stego_value = ""

        self.create_interface()

    def create_text(self, parent, height=5):
        widget = ScrolledText(
            parent,
            height=height,
            font=("Tahoma", 12),
            wrap="word",
            undo=True,
            padx=8,
            pady=8
        )

        widget.tag_configure("rtl", justify="right")
        widget.tag_add("rtl", "1.0", "end")

        return widget

    def get_text(self, widget):
        return widget.get("1.0", "end-1c")

    def set_text(self, widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        widget.tag_add("rtl", "1.0", "end")

    def create_interface(self):

        style = ttk.Style()
        style.configure(
            "TNotebook.Tab",
            font=("Tahoma", 11),
            padding=(20, 10)
        )

        style.configure(
            "TButton",
            font=("Tahoma", 11),
            padding=8
        )

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.embed_tab = tk.Frame(notebook, bg="#f0f2f5")
        self.extract_tab = tk.Frame(notebook, bg="#f0f2f5")

        notebook.add(self.embed_tab, text="جاسازی")
        notebook.add(self.extract_tab, text="استخراج")

        self.create_embed_tab()
        self.create_extract_tab()

        self.status = tk.Label(
            self.root,
            text="آماده",
            font=("Tahoma", 10),
            bg="#e3e8ef",
            anchor="e",
            padx=12
        )

        self.status.pack(fill="x", side="bottom")

    # -------------------------------------------------
    # تب جاسازی
    # -------------------------------------------------

    def create_embed_tab(self):

        frame = self.embed_tab

        tk.Label(
            frame,
            text="متن پوششی (کاور)",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=(15, 5))

        self.cover_in = self.create_text(frame, height=5)
        self.cover_in.pack(fill="both", expand=True, padx=15)

        tk.Label(
            frame,
            text="متن مخفی",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=(12, 5))

        self.secret_in = self.create_text(frame, height=4)
        self.secret_in.pack(fill="both", expand=True, padx=15)

        params = tk.Frame(frame, bg="#f0f2f5")
        params.pack(fill="x", padx=15, pady=12)

        tk.Label(
            params,
            text="r:",
            font=("Arial", 11),
            bg="#f0f2f5"
        ).pack(side="right", padx=5)

        self.r_in = tk.Entry(
            params,
            font=("Arial", 12),
            justify="center",
            width=15
        )
        self.r_in.insert(0, "3.99")
        self.r_in.pack(side="right", padx=5)

        tk.Label(
            params,
            text="x0:",
            font=("Arial", 11),
            bg="#f0f2f5"
        ).pack(side="right", padx=5)

        self.x0_in = tk.Entry(
            params,
            font=("Arial", 12),
            justify="center",
            width=18
        )
        self.x0_in.insert(0, "0.314159265")
        self.x0_in.pack(side="right", padx=5)

        ttk.Button(
            frame,
            text="جاسازی پیام",
            command=self.do_embed
        ).pack(pady=8)

        tk.Label(
            frame,
            text="متن استگو (خروجی)",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=5)

        self.stego_out = self.create_text(frame, height=5)
        self.stego_out.pack(fill="both", expand=True, padx=15)

        ttk.Button(
            frame,
            text="کپی متن استگو",
            command=self.copy_stego
        ).pack(pady=10)

    # -------------------------------------------------
    # تب استخراج
    # -------------------------------------------------

    def create_extract_tab(self):

        frame = self.extract_tab

        tk.Label(
            frame,
            text="متن استگو",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=(15, 5))

        self.stego_in = self.create_text(frame, height=7)
        self.stego_in.pack(fill="both", expand=True, padx=15)

        tk.Label(
            frame,
            text="متن پوششی اصلی (کاور)",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=(12, 5))

        self.cover_in2 = self.create_text(frame, height=4)
        self.cover_in2.pack(fill="both", expand=True, padx=15)

        params = tk.Frame(frame, bg="#f0f2f5")
        params.pack(fill="x", padx=15, pady=12)

        tk.Label(
            params,
            text="r:",
            font=("Arial", 11),
            bg="#f0f2f5"
        ).pack(side="right", padx=5)

        self.r_in2 = tk.Entry(
            params,
            font=("Arial", 12),
            justify="center",
            width=15
        )
        self.r_in2.insert(0, "3.99")
        self.r_in2.pack(side="right", padx=5)

        tk.Label(
            params,
            text="x0:",
            font=("Arial", 11),
            bg="#f0f2f5"
        ).pack(side="right", padx=5)

        self.x0_in2 = tk.Entry(
            params,
            font=("Arial", 12),
            justify="center",
            width=18
        )
        self.x0_in2.insert(0, "0.314159265")
        self.x0_in2.pack(side="right", padx=5)

        ttk.Button(
            frame,
            text="استخراج پیام",
            command=self.do_extract
        ).pack(pady=10)

        tk.Label(
            frame,
            text="پیام استخراج‌شده",
            font=("Tahoma", 12, "bold"),
            bg="#f0f2f5"
        ).pack(anchor="e", padx=15, pady=5)

        self.result_out = self.create_text(frame, height=5)
        self.result_out.pack(fill="both", expand=True, padx=15)

        ttk.Button(
            frame,
            text="کپی پیام استخراج‌شده",
            command=self.copy_result
        ).pack(pady=10)

    # -------------------------------------------------
    # عملیات جاسازی
    # -------------------------------------------------

    def do_embed(self):

        cover = self.get_text(self.cover_in)
        secret = self.get_text(self.secret_in)

        r = self.r_in.get().strip()
        x0 = self.x0_in.get().strip()

        if not cover or not secret:
            messagebox.showwarning(
                "هشدار",
                "لطفاً متن کاور و متن مخفی را وارد کنید."
            )
            return

        if not CheckParameters(r, x0):
            messagebox.showerror(
                "خطای پارامتر",
                "مقادیر r و x0 معتبر نیستند."
            )
            return

        result = EmbedText(cover, secret, r, x0)

        if result is None:
            messagebox.showerror(
                "خطا",
                "جاسازی انجام نشد."
            )
            return

        self.stego_value = result
        self.set_text(self.stego_out, result)

        self.status.config(text="جاسازی با موفقیت انجام شد.")

        messagebox.showinfo(
            "موفقیت",
            "پیام با موفقیت جاسازی شد."
        )

    # -------------------------------------------------
    # عملیات استخراج
    # -------------------------------------------------

    def do_extract(self):

        stego = self.get_text(self.stego_in)
        cover = self.get_text(self.cover_in2)

        r = self.r_in2.get().strip()
        x0 = self.x0_in2.get().strip()

        if not stego or not cover:
            messagebox.showwarning(
                "هشدار",
                "لطفاً متن استگو و متن کاور را وارد کنید."
            )
            return

        if not CheckParameters(r, x0):
            messagebox.showerror(
                "خطای پارامتر",
                "مقادیر r و x0 معتبر نیستند."
            )
            return

        result = ExtractText(stego, cover, r, x0)

        if result is None:
            self.set_text(self.result_out, "")

            messagebox.showerror(
                "خطا",
                "استخراج ناموفق بود. متن استگو، کاور یا پارامترها را بررسی کنید."
            )
            return

        self.set_text(self.result_out, result)

        self.status.config(text="استخراج با موفقیت انجام شد.")

        messagebox.showinfo(
            "موفقیت",
            "پیام با موفقیت استخراج شد."
        )

    # -------------------------------------------------
    # کپی خروجی
    # -------------------------------------------------

    def copy_stego(self):

        if not self.stego_value:
            messagebox.showwarning(
                "هشدار",
                "ابتدا پیام را جاسازی کنید."
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(self.stego_value)
        self.root.update()

        messagebox.showinfo(
            "کپی",
            "متن استگو کپی شد."
        )

    def copy_result(self):

        result = self.get_text(self.result_out)

        if not result:
            messagebox.showwarning(
                "هشدار",
                "پیامی برای کپی وجود ندارد."
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.root.update()

        messagebox.showinfo(
            "کپی",
            "پیام استخراج‌شده کپی شد."
        )


# =====================================================
# اجرای برنامه
# =====================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = StegoApp(root)
    root.mainloop()
