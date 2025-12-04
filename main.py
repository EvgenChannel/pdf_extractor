import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import re
import sys
from pypdf import PdfReader, PdfWriter


class PDFSplitterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✂️ PDF Splitter Pro")
        self.root.geometry("620x480")
        self.root.resizable(False, False)

        # Стиль
        style = ttk.Style()
        style.configure("TButton", padding=4)

        # Переменные
        self.input_path = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.getcwd())
        self.pages_input = tk.StringVar(value="1")
        self.total_pages = tk.StringVar(value="—")
        self.mode = tk.StringVar(value="split_selected")  # split_selected / split_all / merge_selected

        # === Верхний блок: выбор PDF ===
        frame_pdf = ttk.LabelFrame(root, text="📄 PDF-файл", padding=(10, 5))
        frame_pdf.pack(fill="x", padx=15, pady=(15, 10))

        ttk.Entry(frame_pdf, textvariable=self.input_path, width=70, state="readonly").pack(pady=3)
        btn_frame = ttk.Frame(frame_pdf)
        btn_frame.pack()
        ttk.Button(btn_frame, text="📂 Открыть PDF", command=self.select_pdf).pack(side="left", padx=(0, 5))
        ttk.Button(btn_frame, text="🗑️ Очистить", command=self.clear_pdf).pack(side="left")

        self.pages_info_label = ttk.Label(
            frame_pdf,
            textvariable=self.total_pages,
            font=("Arial", 9, "bold"),
            foreground="#1a5fb4"
        )
        self.pages_info_label.pack(pady=(5, 0))

        # Поддержка drag & drop
        self.root.drop_target_register("DND_Files")
        self.root.dnd_bind("<<Drop>>", self.on_drop)

        # === Папка вывода ===
        frame_out = ttk.LabelFrame(root, text="📁 Папка сохранения", padding=(10, 5))
        frame_out.pack(fill="x", padx=15, pady=(0, 10))
        ttk.Entry(frame_out, textvariable=self.output_dir, width=70, state="readonly").pack(pady=3)
        ttk.Button(frame_out, text="📁 Выбрать папку", command=self.select_output_dir).pack()

        # === Выбор страниц ===
        frame_pages = ttk.LabelFrame(root, text="🔢 Выбор страниц", padding=(10, 5))
        frame_pages.pack(fill="x", padx=15, pady=(0, 10))

        self.pages_entry = ttk.Entry(frame_pages, textvariable=self.pages_input, width=70)
        self.pages_entry.pack(pady=(0, 5))
        self.pages_entry.bind("<KeyRelease>", self.on_pages_change)

        hint = (
            "Формат: 1, 3-5, 7 → страницы 1,3,4,5,7\n"
            "Пробелы допустимы. Диапазоны включительно."
        )
        ttk.Label(frame_pages, text=hint, font=("Arial", 8), foreground="gray").pack(anchor="w")

        # === Режимы обработки ===
        frame_mode = ttk.LabelFrame(root, text="⚙️ Действие", padding=(10, 5))
        frame_mode.pack(fill="x", padx=15, pady=(0, 10))

        r1 = ttk.Radiobutton(
            frame_mode, text="Разделить выбранные страницы → отдельные файлы",
            variable=self.mode, value="split_selected"
        )
        r1.pack(anchor="w")

        r2 = ttk.Radiobutton(
            frame_mode, text="Объединить выбранные страницы → один PDF",
            variable=self.mode, value="merge_selected"
        )
        r2.pack(anchor="w")

        # Кнопка "разделить ВСЕ страницы"
        self.split_all_btn = ttk.Button(
            frame_mode,
            text="✂️ Разделить ВСЕ страницы (по одной на файл)",
            command=self.split_all_pages,
            style="Accent.TButton"
        )
        self.split_all_btn.pack(pady=(8, 0))

        # === Кнопка выполнения и статус ===
        self.go_button = ttk.Button(
            root, text="🚀 Выполнить", command=self.run_action, state="disabled"
        )
        self.go_button.pack(pady=(5, 8))

        self.status_label = ttk.Label(root, text="", foreground="gray", font=("Arial", 9))
        self.status_label.pack()

        # Обновление состояния
        self.input_path.trace_add("write", self.check_ready)
        self.output_dir.trace_add("write", self.check_ready)
        self.pages_input.trace_add("write", self.check_ready)

        # Инициализация стиля для акцентной кнопки (если поддерживается)
        try:
            style.configure("Accent.TButton", background="#4CAF50", foreground="white")
        except:
            pass

    # ========== Методы взаимодействия ==========
    def on_drop(self, event):
        files = event.data
        if isinstance(files, str):
            files = files.strip('{}').split()
        for f in files:
            if f.lower().endswith('.pdf'):
                self.load_pdf(f)
                return
        messagebox.showwarning("Drag & Drop", "Перетащите PDF-файл.")

    def select_pdf(self):
        path = filedialog.askopenfilename(
            title="Выберите PDF-файл", filetypes=[("PDF файлы", "*.pdf")]
        )
        if path:
            self.load_pdf(path)

    def load_pdf(self, path):
        try:
            reader = PdfReader(path)
            n = len(reader.pages)
            self.input_path.set(path)
            self.total_pages.set(f"📄 Всего страниц: {n}" if n > 0 else "📄 Пустой PDF")
            if n > 0:
                self.pages_input.set(f"1-{n}")
        except Exception as e:
            messagebox.showerror("Ошибка PDF", f"Не удалось открыть PDF:\n{e}")
            self.input_path.set("")
            self.total_pages.set("—")

    def clear_pdf(self):
        self.input_path.set("")
        self.total_pages.set("—")
        self.pages_input.set("")

    def select_output_dir(self):
        path = filedialog.askdirectory(title="Папка для сохранения")
        if path:
            self.output_dir.set(path)

    def on_pages_change(self, event=None):
        self.check_ready()

    def check_ready(self, *args):
        ready = bool(self.input_path.get() and self.output_dir.get())
        self.go_button.config(state="normal" if ready else "disabled")
        self.split_all_btn.config(state="normal" if ready else "disabled")

    # ========== Логика обработки страниц ==========
    def parse_page_spec(self, spec: str, total: int) -> list:
        spec = re.sub(r"\s", "", spec)
        if not spec:
            raise ValueError("Не указаны страницы.")
        pages = set()
        parts = spec.split(",")
        range_re = re.compile(r"^(\d+)-(\d+)$")
        single_re = re.compile(r"^\d+$")
        for part in parts:
            if not part:
                continue
            if range_re.match(part):
                a, b = map(int, range_re.match(part).groups())
                if a > b:
                    raise ValueError(f"Диапазон {part}: начало > конца")
                if a < 1 or b > total:
                    raise ValueError(f"Страницы {a}-{b} вне диапазона [1–{total}]")
                pages.update(range(a, b + 1))
            elif single_re.match(part):
                n = int(part)
                if n < 1 or n > total:
                    raise ValueError(f"Страница {n} вне диапазона [1–{total}]")
                pages.add(n)
            else:
                raise ValueError(f"Некорректный формат: '{part}'")
        if not pages:
            raise ValueError("Не удалось выбрать ни одной страницы.")
        return sorted(pages)

    # ========== Основные действия ==========
    def split_all_pages(self):
        """Разделить ВСЕ страницы — как в первой версии"""
        try:
            pdf_path = self.input_path.get()
            out_dir = self.output_dir.get()

            reader = PdfReader(pdf_path)
            total = len(reader.pages)
            if total == 0:
                raise ValueError("PDF пуст.")

            self.status_label.config(text="Разделение всех страниц...", foreground="blue")
            self.root.update()

            base = os.path.splitext(os.path.basename(pdf_path))[0]
            for i, page in enumerate(reader.pages, 1):
                writer = PdfWriter()
                writer.add_page(page)
                out_path = os.path.join(out_dir, f"{base}_page_{i}.pdf")
                with open(out_path, "wb") as f:
                    writer.write(f)

            self.status_label.config(text=f"✅ Все {total} страниц сохранены.", foreground="green")
            messagebox.showinfo("Готово", f"Создано {total} файлов в:\n{out_dir}")

        except Exception as e:
            self.status_label.config(text=f"❌ Ошибка: {e}", foreground="red")
            messagebox.showerror("Ошибка", str(e))

    def run_action(self):
        try:
            pdf_path = self.input_path.get()
            out_dir = self.output_dir.get()
            mode = self.mode.get()

            reader = PdfReader(pdf_path)
            total = len(reader.pages)
            if total == 0:
                raise ValueError("PDF не содержит страниц.")

            if mode in ("split_selected", "merge_selected"):
                spec = self.pages_input.get().strip()
                pages = self.parse_page_spec(spec, total)
            else:
                raise RuntimeError("Некорректный режим")

            self.status_label.config(text="Обработка...", foreground="blue")
            self.root.update()

            base = os.path.splitext(os.path.basename(pdf_path))[0]

            if mode == "split_selected":
                created = []
                for p in pages:
                    writer = PdfWriter()
                    writer.add_page(reader.pages[p - 1])
                    out_name = f"{base}_page_{p}.pdf"
                    with open(os.path.join(out_dir, out_name), "wb") as f:
                        writer.write(f)
                    created.append(out_name)
                self._show_success(f"Создано {len(created)} файл(ов)", created, out_dir)

            elif mode == "merge_selected":
                writer = PdfWriter()
                for p in pages:
                    writer.add_page(reader.pages[p - 1])
                out_name = f"{base}_selected_pages.pdf"
                out_path = os.path.join(out_dir, out_name)
                with open(out_path, "wb") as f:
                    writer.write(f)
                self._show_success(f"Создан 1 файл", [out_name], out_dir)

        except Exception as e:
            self.status_label.config(text=f"❌ Ошибка: {e}", foreground="red")
            messagebox.showerror("Ошибка", str(e))

    def _show_success(self, msg: str, filenames: list, out_dir: str):
        self.status_label.config(text="✅ " + msg, foreground="green")
        short_list = "\n".join(filenames[:5])
        extra = f"\n... и ещё {len(filenames) - 5}" if len(filenames) > 5 else ""
        messagebox.showinfo(
            "Успех",
            f"{msg}:\n{short_list}{extra}\n\n📁 Папка: {out_dir}"
        )


# --- Добавление поддержки DnD ---
# Патч для tkinterDnD (если установлен), иначе — без DnD (но всё остальное работает)
try:
    import tkinterdnd2
    # tkinterdnd2 заменяет Tk
    root = tkinterdnd2.Tk()
except ImportError:
    root = tk.Tk()
    # Имитируем регистрацию (чтобы не падало), но DnD не будет работать
    root.drop_target_register = lambda *args: None
    root.dnd_bind = lambda *args: None


if __name__ == "__main__":
    # Подсказка при запуске без tkinterdnd2
    if 'tkinterdnd2' not in sys.modules:
        print("💡 Подсказка: для drag & drop установите: pip install tkinterdnd2")

    app = PDFSplitterApp(root)
    root.mainloop()