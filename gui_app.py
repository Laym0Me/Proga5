import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import sys
import threading
from datetime import datetime
import shutil
import csv

class SortApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Внешняя сортировка – Каталог литературы")
        self.root.geometry("1100x850")
        self.data_file = tk.StringVar(value="data.csv")
        self.sort_key = tk.IntVar(value=0)
        self.sort_order = tk.IntVar(value=0)
        self.language = tk.StringVar(value="python")
        self.sorting_in_progress = False
        self.cpp_compiler_path = None
        self.standard_genres = ["Стих", "Поэма", "Рассказ", "Повесть", "Роман", "Драма", "Эссе"]
        self.find_cpp_compiler()
        self.setup_ui()
        self.setup_context_menu()

    def find_cpp_compiler(self):
        possible = [r"C:\msys64\mingw64\bin\g++.exe", r"C:\msys64\ucrt64\bin\g++.exe", "g++", "g++.exe"]
        for p in possible:
            if os.path.exists(p) or shutil.which(p):
                self.cpp_compiler_path = p
                return True
        return False

    def setup_ui(self):
        main = ttk.Frame(self.root, padding="10")
        main.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        title = ttk.Label(main, text="Внешняя сортировка больших файлов\nКаталог литературных произведений",
                          font=('Arial', 16, 'bold'), justify='center')
        title.grid(row=0, column=0, columnspan=4, pady=10)

        self.setup_generation_frame(main)
        self.setup_file_frame(main)
        self.setup_sort_frame(main)
        self.setup_control_frame(main)
        self.setup_filter_frame(main)
        self.setup_output_frame(main)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(6, weight=1)

    def setup_generation_frame(self, parent):
        frame = ttk.LabelFrame(parent, text="Генерация данных (литература)", padding="10")
        frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="Размер (ГБ):").grid(row=0, column=0, sticky=tk.W)
        self.size_var = tk.StringVar(value="1.1")
        self.size_spinbox = ttk.Spinbox(frame, from_=0.1, to=2.0, increment=0.1,
                                        textvariable=self.size_var, width=10)
        self.size_spinbox.grid(row=0, column=1, padx=5)

        ttk.Button(frame, text="Сгенерировать (полный)", command=self.generate_full_data).grid(row=0, column=2, padx=5)
        ttk.Button(frame, text="Сгенерировать (тестовый)", command=self.generate_test_data).grid(row=0, column=3, padx=5)
        self.gen_status = ttk.Label(frame, text="", foreground="blue")
        self.gen_status.grid(row=0, column=4, padx=10)

    def setup_file_frame(self, parent):
        frame = ttk.LabelFrame(parent, text="Выбор файла", padding="10")
        frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="Файл данных:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(frame, textvariable=self.data_file, width=60).grid(row=0, column=1, padx=5)
        ttk.Button(frame, text="Обзор", command=self.select_file).grid(row=0, column=2, padx=5)
        self.file_info_label = ttk.Label(frame, text="", foreground="gray")
        self.file_info_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=5)
        self.update_file_info()

    def setup_sort_frame(self, parent):
        frame = ttk.LabelFrame(parent, text="Настройки сортировки", padding="10")
        frame.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="Язык:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Radiobutton(frame, text="Python", variable=self.language, value="python").grid(row=0, column=1, sticky=tk.W)
        if self.cpp_compiler_path:
            ttk.Radiobutton(frame, text="C++", variable=self.language, value="cpp").grid(row=0, column=2, sticky=tk.W)
        else:
            ttk.Radiobutton(frame, text="C++ (недоступен)", variable=self.language, value="cpp", state="disabled").grid(row=0, column=2, sticky=tk.W)

        ttk.Label(frame, text="Ключ сортировки:").grid(row=1, column=0, sticky=tk.W, pady=5)
        keys = [("Автор",0),("Название",1),("Жанр",2),("Страниц",3),("Дата публ.",4),("Доступность",5)]
        for i, (text, val) in enumerate(keys):
            ttk.Radiobutton(frame, text=text, variable=self.sort_key, value=val).grid(row=1, column=i+1, sticky=tk.W, padx=5)

        ttk.Label(frame, text="Порядок сортировки:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Radiobutton(frame, text="По возрастанию", variable=self.sort_order, value=0).grid(row=2, column=1, sticky=tk.W, padx=5)
        ttk.Radiobutton(frame, text="По убыванию", variable=self.sort_order, value=1).grid(row=2, column=2, sticky=tk.W, padx=5)

    def setup_control_frame(self, parent):
        frame = ttk.Frame(parent)
        frame.grid(row=4, column=0, columnspan=4, pady=10)
        self.sort_btn = ttk.Button(frame, text="Начать сортировку", command=self.start_sort, width=20)
        self.sort_btn.grid(row=0, column=0, padx=5)
        ttk.Button(frame, text="Проверить результат", command=self.verify_sort, width=20).grid(row=0, column=1, padx=5)
        ttk.Button(frame, text="Просмотреть файл", command=self.view_file, width=20).grid(row=0, column=2, padx=5)
        ttk.Button(frame, text="Статистика", command=self.show_statistics, width=20).grid(row=0, column=3, padx=5)
        ttk.Button(frame, text="Очистить вывод", command=self.clear_output, width=20).grid(row=0, column=4, padx=5)

    def setup_filter_frame(self, parent):
        frame = ttk.LabelFrame(parent, text="Фильтрация по жанру", padding="10")
        frame.grid(row=5, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=5)

        ttk.Button(frame, text="Все", command=lambda: self.filter_by_genre(None)).grid(row=0, column=0, padx=2)
        ttk.Button(frame, text="Иные", command=lambda: self.filter_by_genre("__OTHER__")).grid(row=0, column=1, padx=2)

        for idx, genre in enumerate(self.standard_genres, start=2):
            btn = ttk.Button(frame, text=genre, command=lambda g=genre: self.filter_by_genre(g))
            btn.grid(row=0, column=idx, padx=2)

    def setup_output_frame(self, parent):
        frame = ttk.LabelFrame(parent, text="Вывод", padding="10")
        frame.grid(row=6, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text = tk.Text(text_frame, height=20, width=100, font=('Consolas', 10), yscrollcommand=scrollbar.set, wrap=tk.WORD)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.output_text.yview)
        self.output_text.tag_config("timestamp", foreground="gray")
        self.output_text.tag_config("info", foreground="black")
        self.output_text.tag_config("error", foreground="red")
        self.output_text.tag_config("success", foreground="green")
        self.output_text.tag_config("warning", foreground="orange")

    def setup_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Копировать", command=self.copy_selected)
        self.context_menu.add_command(label="Копировать всё", command=self.copy_all)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Очистить", command=self.clear_output)
        self.output_text.bind("<Button-3>", self.show_context_menu)
        self.output_text.bind("<Control-c>", lambda e: self.copy_selected())
        self.output_text.bind("<Control-a>", lambda e: self.select_all())

    def show_context_menu(self, event): self.context_menu.post(event.x_root, event.y_root)
    def copy_selected(self):
        try: selected = self.output_text.get(tk.SEL_FIRST, tk.SEL_LAST); self.root.clipboard_clear(); self.root.clipboard_append(selected)
        except: pass
    def copy_all(self): self.root.clipboard_clear(); self.root.clipboard_append(self.output_text.get(1.0, tk.END))
    def select_all(self): self.output_text.tag_add(tk.SEL, 1.0, tk.END); self.output_text.mark_set(tk.INSERT, 1.0)

    def log(self, msg, tag="info"):
        ts = datetime.now().strftime("%H:%M:%S")
        self.output_text.insert(tk.END, f"[{ts}] ", "timestamp")
        self.output_text.insert(tk.END, f"{msg}\n", tag)
        self.output_text.see(tk.END)
        self.root.update()

    def update_file_info(self):
        fn = self.data_file.get()
        if os.path.exists(fn):
            size = os.path.getsize(fn)/(1024*1024)
            self.file_info_label.config(text=f"Файл существует: {size:.1f} МБ", foreground="green")
        else:
            self.file_info_label.config(text="Файл не найден", foreground="red")

    def select_file(self):
        fn = filedialog.askopenfilename(title="Выберите CSV", filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt")])
        if fn: self.data_file.set(fn); self.update_file_info(); self.log(f"Выбран файл: {fn}")

    def run_subprocess(self, cmd, timeout=600):
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
            out, err = p.communicate(timeout=timeout)
            return p.returncode, out, err
        except subprocess.TimeoutExpired:
            p.kill(); return -1, "", "Таймаут"
        except Exception as e: return -1, "", str(e)

    def generate_full_data(self):
        if self.sorting_in_progress:
            return
        size_gb = float(self.size_var.get())
        def gen():
            self.sorting_in_progress = True
            self.gen_status.config(text="Генерация...", foreground="orange")
            self.log(f"Генерация полного файла ({size_gb} ГБ) литературных данных...", "info")
            cmd = [sys.executable, 'generate_data.py', '--output', 'data.csv', '--size', str(size_gb)]
            rc, out, err = self.run_subprocess(cmd, timeout=600)
            if rc == 0:
                self.log("Генерация завершена!", "success")
                self.update_file_info()
                self.gen_status.config(text="Готово", foreground="green")
            else:
                self.log("Ошибка генерации", "error")
                self.gen_status.config(text="Ошибка", foreground="red")
            self.sorting_in_progress = False
        threading.Thread(target=gen, daemon=True).start()

    def generate_test_data(self):
        if self.sorting_in_progress:
            return
        def gen():
            self.sorting_in_progress = True
            self.gen_status.config(text="Генерация тестовых...", foreground="orange")
            self.log("Генерация тестовых данных (100,000 записей)", "info")
            cmd = [sys.executable, 'generate_data.py', '--test']
            rc, out, err = self.run_subprocess(cmd, timeout=120)
            if rc == 0:
                self.log("Тестовые данные созданы!", "success")
                self.update_file_info()
                self.gen_status.config(text="Готово", foreground="green")
            else:
                self.log("Ошибка", "error")
                self.gen_status.config(text="Ошибка", foreground="red")
            self.sorting_in_progress = False
        threading.Thread(target=gen, daemon=True).start()

    def compile_cpp(self) -> bool:
        if os.path.exists("external_sort.exe"): return True
        self.log("Компиляция C++...", "warning")
        compiler = self.cpp_compiler_path
        if not compiler or not shutil.which(compiler):
            self.log("Компилятор не найден", "error")
            return False
        cmd = [compiler, '-O3', '-std=c++17', 'external_sort.cpp', '-o', 'external_sort.exe']
        rc, out, err = self.run_subprocess(cmd, timeout=60)
        if rc == 0 and os.path.exists("external_sort.exe"):
            self.log("Компиляция успешна", "success")
            return True
        self.log("Ошибка компиляции", "error")
        return False

    def start_sort(self):
        if self.sorting_in_progress: messagebox.showwarning("Внимание", "Операция уже выполняется"); return
        if not os.path.exists(self.data_file.get()): messagebox.showerror("Ошибка", "Файл не найден"); return
        if self.language.get() == "cpp" and not self.compile_cpp(): messagebox.showwarning("Внимание", "Ошибка компиляции C++"); self.language.set("python")
        def sort():
            self.sorting_in_progress = True
            self.sort_btn.config(state="disabled")
            self.log("="*60, "info")
            self.log("НАЧАЛО СОРТИРОВКИ", "success")
            self.log(f"Файл: {self.data_file.get()}")
            self.log(f"Язык: {self.language.get().upper()}")
            key_names = ["Автор","Название","Жанр","Страниц","Дата","Доступность"]
            order_str = "возрастание" if self.sort_order.get() == 0 else "убывание"
            self.log(f"Ключ: {key_names[self.sort_key.get()]}, Порядок: {order_str}")
            self.log("="*60)
            if self.language.get() == "python":
                cmd = [sys.executable, 'external_sort.py', self.data_file.get(), 'sorted.txt', str(self.sort_key.get())]
                if self.sort_order.get() == 1:
                    cmd.append('--reverse')
            else:
                cmd = ['external_sort.exe', self.data_file.get(), 'sorted.txt', str(self.sort_key.get())]
                if self.sort_order.get() == 1:
                    cmd.append('--reverse')
            rc, out, err = self.run_subprocess(cmd, timeout=600)
            if out:
                for line in out.split('\n')[-30:]:
                    if line.strip(): self.log(line, "info")
            if rc == 0: self.log("СОРТИРОВКА ЗАВЕРШЕНА!", "success")
            else: self.log("ОШИБКА СОРТИРОВКИ", "error")
            self.sorting_in_progress = False
            self.sort_btn.config(state="normal")
        threading.Thread(target=sort, daemon=True).start()

    def verify_sort(self):
        if not os.path.exists("sorted.txt"):
            messagebox.showerror("Ошибка", "Файл sorted.txt не найден")
            return
        self.log("\n" + "=" * 60, "info")
        self.log("ПРОВЕРКА СОРТИРОВКИ", "warning")
        cmd = [sys.executable, 'verify_sort.py', 'sorted.txt', '--key', str(self.sort_key.get()), '--check']
        returncode, stdout, stderr = self.run_subprocess(cmd, timeout=30)
        if stdout:
            self.log(stdout, "info")
        if stderr:
            self.log(stderr, "error")

    def view_file(self):
        if not os.path.exists("sorted.txt"): messagebox.showerror("Ошибка", "sorted.txt не найден"); return
        self.log("Содержимое sorted.txt (первые 30 строк):", "info")
        self.log("-"*60, "info")
        with open('sorted.txt', 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i >= 30: break
                self.log(line.strip(), "info")

    def show_statistics(self):
        fn = self.data_file.get()
        if not os.path.exists(fn): messagebox.showerror("Ошибка", f"Файл {fn} не найден"); return
        self.log("\n"+"="*60, "info"); self.log("СТАТИСТИКА ПО ДАННЫМ", "warning")
        with open(fn, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            total = 0
            by_genre = {}
            by_avail = {}
            pages_sum, pages_min, pages_max = 0, float('inf'), 0
            for row in reader:
                total += 1
                genre = row[2]; by_genre[genre] = by_genre.get(genre,0)+1
                avail = row[5]; by_avail[avail] = by_avail.get(avail,0)+1
                pages = int(row[3]); pages_sum += pages; pages_min = min(pages_min, pages); pages_max = max(pages_max, pages)
            self.log(f"\nВсего произведений: {total:,}", "info")
            self.log("\nПо жанрам:", "info")
            for g, c in sorted(by_genre.items()): self.log(f"  {g}: {c:,} ({c/total*100:.1f}%)", "info")
            self.log("\nДоступность:", "info")
            for a, c in by_avail.items(): self.log(f"  {a}: {c:,} ({c/total*100:.1f}%)", "info")
            self.log(f"\nСтраницы: мин {pages_min}, макс {pages_max}, среднее {pages_sum/total:.1f}", "info")

    def filter_by_genre(self, genre):
        filename = "sorted.txt"
        if not os.path.exists(filename):
            messagebox.showerror("Ошибка", "Файл sorted.txt не найден")
            return

        self.log("\n" + "=" * 100, "info")
        if genre is None:
            self.log("ВСЕ ПРОИЗВЕДЕНИЯ", "warning")
        elif genre == "__OTHER__":
            self.log("ИНЫЕ ЖАНРЫ (не входящие в стандартный список)", "warning")
        else:
            self.log(f"ЖАНР: {genre}", "warning")
        self.log("=" * 100, "info")

        all_genres_in_file = set()
        other_genres_found = set()
        count = 0
        header = None

        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)

            self.log(f"{header[0]:<25} {header[1]:<35} {header[2]:<12} {header[3]:<8} {header[4]:<15} {header[5]:<12}", "info")
            self.log("-" * 100, "info")

            for row in reader:
                if len(row) < 6:
                    continue
                current_genre = row[2].strip()
                all_genres_in_file.add(current_genre)

                if genre is None:
                    pass
                elif genre == "__OTHER__":
                    if current_genre in self.standard_genres:
                        continue
                    other_genres_found.add(current_genre)
                else:
                    if current_genre != genre:
                        continue

                self.log(f"{row[0]:<25} {row[1]:<35} {row[2]:<12} {row[3]:<8} {row[4]:<15} {row[5]:<12}", "info")
                count += 1
                if count >= 50:
                    break

        self.log(f"\nВсе жанры в файле: {', '.join(sorted(all_genres_in_file))}", "info")
        if genre == "__OTHER__" and other_genres_found:
            self.log(f"Иные жанры: {', '.join(sorted(other_genres_found))}", "info")

        if count == 0:
            if genre == "__OTHER__":
                self.log("Нет произведений с иными жанрами", "warning")
            else:
                self.log("Нет произведений в выбранном жанре", "warning")
        elif count == 50:
            self.log("\n... (показаны первые 50)", "info")
        self.log("-" * 100, "info")

    def clear_output(self):
        self.output_text.delete(1.0, tk.END)
        self.log("Вывод очищен", "info")

def main():
    root = tk.Tk()
    app = SortApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()