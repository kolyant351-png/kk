import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import os
import json
import csv
from datetime import datetime
from pathlib import Path
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from extractors import (
    CryptoExtractor,
    CredentialExtractor,
    BankCardExtractor,
    APITokenExtractor,
    CertificateExtractor,
    PrivateKeyExtractor,
    GiftCardExtractor,
    PasswordExtractor,
    AccountExtractor
)
from parsers import FileParser

class SensitiveDataScanner:
    def __init__(self, root):
        self.root = root
        self.root.title("МАЛА - Модульный Анализатор Личного Архива v3.0")
        self.root.geometry("1900x1050")
        
        self.selected_paths = []
        self.all_results = []
        self.is_scanning = False
        self.scan_logs = []
        self.stats = {
            'files_total': 0,
            'files_processed': 0,
            'items_found': 0,
            'good': 0,
            'invalid': 0,
            'remaining': 0
        }
        
        self.setup_ui()
    
    def setup_ui(self):
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(top_frame, text="Путь:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.folder_var = tk.StringVar()
        ttk.Entry(top_frame, textvariable=self.folder_var, width=45).grid(row=0, column=1, padx=5)
        
        ttk.Button(top_frame, text="Выбрать папку", command=self.select_folder).grid(row=0, column=2, padx=2)
        ttk.Button(top_frame, text="Выбрать файлы", command=self.select_files).grid(row=0, column=3, padx=2)
        
        ttk.Label(top_frame, text="Рекурсивно:").grid(row=0, column=4, sticky=tk.W, padx=5)
        self.recursive_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top_frame, variable=self.recursive_var).grid(row=0, column=5, sticky=tk.W)
        
        ttk.Label(top_frame, text="Потоков:").grid(row=0, column=6, sticky=tk.W, padx=5)
        self.threads_var = tk.IntVar(value=4)
        ttk.Spinbox(top_frame, from_=1, to=16, textvariable=self.threads_var, width=5).grid(row=0, column=7, padx=5)
        
        cat_frame = ttk.LabelFrame(self.root, text="Категории для поиска")
        cat_frame.pack(fill=tk.X, padx=10, pady=5)
        
        cat_grid = ttk.Frame(cat_frame)
        cat_grid.pack(fill=tk.X, padx=5, pady=5)
        
        self.cat_crypto = tk.BooleanVar(value=True)
        self.cat_seeds = tk.BooleanVar(value=True)
        self.cat_gift = tk.BooleanVar(value=True)
        self.cat_cards = tk.BooleanVar(value=True)
        self.cat_creds = tk.BooleanVar(value=True)
        self.cat_tokens = tk.BooleanVar(value=True)
        self.cat_certs = tk.BooleanVar(value=True)
        self.cat_hashes = tk.BooleanVar(value=True)
        self.cat_encoding = tk.BooleanVar(value=True)
        self.cat_accounts = tk.BooleanVar(value=True)
        self.cat_privatekey = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(cat_grid, text="Крипто-адреса", variable=self.cat_crypto).grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Seed фразы", variable=self.cat_seeds).grid(row=0, column=1, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Gift Cards", variable=self.cat_gift).grid(row=0, column=2, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Банковские карты", variable=self.cat_cards).grid(row=0, column=3, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Email:Password", variable=self.cat_creds).grid(row=0, column=4, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Private Key", variable=self.cat_privatekey).grid(row=0, column=5, sticky=tk.W, padx=5)
        
        ttk.Checkbutton(cat_grid, text="API Токены", variable=self.cat_tokens).grid(row=1, column=0, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Сертификаты", variable=self.cat_certs).grid(row=1, column=1, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Хэши", variable=self.cat_hashes).grid(row=1, column=2, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="Кодировки", variable=self.cat_encoding).grid(row=1, column=3, sticky=tk.W, padx=5)
        ttk.Checkbutton(cat_grid, text="User/Аккаунты", variable=self.cat_accounts).grid(row=1, column=4, sticky=tk.W, padx=5)
        
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.start_btn = ttk.Button(btn_frame, text="▶ Начать сканирование", command=self.start_scan)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(btn_frame, text="⏹ Остановить", command=self.stop_scan, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(btn_frame, text="📄 Очистить", command=self.clear_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Экспорт JSON", command=lambda: self.export('json')).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Экспорт CSV", command=lambda: self.export('csv')).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📝 Экспорт TXT", command=lambda: self.export('txt')).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить логи", command=self.save_logs).pack(side=tk.LEFT, padx=5)
        
        stats_frame = ttk.LabelFrame(self.root, text="Статистика")
        stats_frame.pack(fill=tk.X, padx=10, pady=5)
        
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(stats_grid, text="Файлов:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.stat_total = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.stat_total, font=('Arial', 10, 'bold')).grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Обработано:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.stat_processed = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.stat_processed, font=('Arial', 10, 'bold')).grid(row=0, column=3, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Осталось:").grid(row=0, column=4, sticky=tk.W, padx=5)
        self.stat_remaining = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.stat_remaining, font=('Arial', 10, 'bold'), foreground='orange').grid(row=0, column=5, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Найдено Good:").grid(row=0, column=6, sticky=tk.W, padx=5)
        self.stat_good = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.stat_good, font=('Arial', 10, 'bold'), foreground='green').grid(row=0, column=7, sticky=tk.W, padx=5)
        
        ttk.Label(stats_grid, text="Invalid:").grid(row=0, column=8, sticky=tk.W, padx=5)
        self.stat_invalid = tk.StringVar(value="0")
        ttk.Label(stats_grid, textvariable=self.stat_invalid, font=('Arial', 10, 'bold'), foreground='red').grid(row=0, column=9, sticky=tk.W, padx=5)
        
        self.progress_var = tk.IntVar()
        self.progress = ttk.Progressbar(self.root, variable=self.progress_var, maximum=100)
        self.progress.pack(fill=tk.X, padx=10, pady=5)
        
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 0))
        
        results_tab = ttk.Frame(notebook)
        notebook.add(results_tab, text="Результаты")
        
        filter_frame = ttk.Frame(results_tab)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="Фильтр по категории:").pack(side=tk.LEFT, padx=5)
        self.filter_var = tk.StringVar(value="Все")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, width=25, state='readonly')
        filter_combo['values'] = (
            'Все',
            '--- Криптовалюты ---',
            'Криптовалюта',
            'Seed-фразы',
            '--- Подарочные карты ---',
            'Подарочные карты',
            '--- Банковские данные ---',
            'Банковские карты',
            '--- Токены и ключи ---',
            'API Токены',
            'Private Key',
            'Логины и пароли',
            'Аккаунты',
            '--- Сертификаты ---',
            'Сертификаты',
            '--- Кодировки ---',
            'Кодировки',
            'Хэши'
        )
        filter_combo.pack(side=tk.LEFT, padx=5)
        filter_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filter())
        
        columns = ('Тип', 'Категория', 'Значение', 'Файл', 'Статус')
        self.tree = ttk.Treeview(results_tab, columns=columns, show='headings', height=15)
        
        self.tree.heading('Тип', text='Тип')
        self.tree.heading('Категория', text='Категория')
        self.tree.heading('Значение', text='Значение')
        self.tree.heading('Файл', text='Файл')
        self.tree.heading('Статус', text='Статус')
        
        self.tree.column('Тип', width=150)
        self.tree.column('Категория', width=120)
        self.tree.column('Значение', width=500)
        self.tree.column('Файл', width=250)
        self.tree.column('Статус', width=80)
        
        vsb = ttk.Scrollbar(results_tab, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(results_tab, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        vsb.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
        words_tab = ttk.Frame(notebook)
        notebook.add(words_tab, text="Список слов")
        
        words_info = ttk.Label(words_tab, text="Введите список слов для дополнительной фильтрации (по одному на строку)")
        words_info.pack(fill=tk.X, padx=5, pady=5)
        
        self.words_text = scrolledtext.ScrolledText(words_tab, width=80, wrap=tk.WORD)
        self.words_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        logs_frame = ttk.LabelFrame(self.root, text="Логи")
        logs_frame.pack(fill=tk.BOTH, padx=10, pady=(5, 5))
        
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=8, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.status_var = tk.StringVar(value="Готов к работе")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, padx=10, pady=(0, 5))
    
    def log(self, message):
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {message}"
        self.scan_logs.append(log_entry)
        self.log_text.insert(tk.END, log_entry + '\n')
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def select_folder(self):
        folder = filedialog.askdirectory(title="Выберите папку для сканирования")
        if folder:
            self.folder_var.set(folder)
            self.selected_paths = [folder]
            self.log(f"Выбрана папка: {folder}")
    
    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Выберите файлы для сканирования",
            filetypes=[("Текстовые файлы", "*.txt"), ("JSON файлы", "*.json"), ("Email файлы", "*.eml"), ("Все файлы", "*.*")]
        )
        if files:
            self.selected_paths = list(files)
            self.folder_var.set(f"{len(files)} файл(ов) выбрано")
            self.log(f"Выбрано файлов: {len(files)}")
    
    def start_scan(self):
        if not self.selected_paths:
            messagebox.showerror("Ошибка", "Выберите папку или файлы для сканирования")
            return
        
        self.is_scanning = True
        self.scan_logs = []
        self.all_results = []
        self.stats = {'files_total': 0, 'files_processed': 0, 'items_found': 0, 'good': 0, 'invalid': 0, 'remaining': 0}
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("Сканирование...")
        
        self.log("=" * 60)
        self.log("Начало сканирования")
        self.log(f"Выбрано путей: {len(self.selected_paths)}")
        
        thread = threading.Thread(target=self.scan_thread, daemon=True)
        thread.start()
    
    def stop_scan(self):
        self.is_scanning = False
        self.log("Остановка пользователем...")
        self.status_var.set("Остановлено")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def scan_thread(self):
        try:
            files = []
            self.log("Поиск файлов...")
            
            for path in self.selected_paths:
                if os.path.isdir(path):
                    if self.recursive_var.get():
                        for root, dirs, filenames in os.walk(path):
                            for filename in filenames:
                                if filename.endswith(('.txt', '.json', '.eml')):
                                    files.append(os.path.join(root, filename))
                    else:
                        for filename in os.listdir(path):
                            filepath = os.path.join(path, filename)
                            if os.path.isfile(filepath) and filename.endswith(('.txt', '.json', '.eml')):
                                files.append(filepath)
                elif os.path.isfile(path):
                    files.append(path)
            
            self.stats['files_total'] = len(files)
            self.stats['remaining'] = len(files)
            self.stat_total.set(str(len(files)))
            self.stat_remaining.set(str(len(files)))
            self.log(f"Найдено файлов: {len(files)}")
            
            if len(files) == 0:
                self.log("Файлы для обработки не найдены!")
                messagebox.showwarning("Предупреждение", "Файлы для обработки не найдены!")
                self.start_btn.config(state=tk.NORMAL)
                self.stop_btn.config(state=tk.DISABLED)
                return
            
            num_threads = self.threads_var.get()
            self.log(f"Использование потоков: {num_threads}")
            
            files_processed = 0
            with ThreadPoolExecutor(max_workers=num_threads) as executor:
                future_to_file = {executor.submit(self.scan_file, file_path): file_path for file_path in files}
                
                for future in as_completed(future_to_file):
                    if not self.is_scanning:
                        executor.shutdown(wait=False, cancel_futures=True)
                        break
                    
                    file_path = future_to_file[future]
                    try:
                        future.result()
                    except Exception as e:
                        self.log(f"Ошибка при обработке {Path(file_path).name}: {str(e)}")
                    
                    files_processed += 1
                    self.stats['files_processed'] = files_processed
                    self.stats['remaining'] = len(files) - files_processed
                    
                    progress = int(files_processed / len(files) * 100) if len(files) > 0 else 0
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                    self.root.after(0, lambda f=Path(file_path).name: self.status_var.set(f"Обработка: {f}"))
                    self.root.after(0, lambda: self.stat_processed.set(str(self.stats['files_processed'])))
                    self.root.after(0, lambda: self.stat_remaining.set(str(self.stats['remaining'])))
            
            self.log(f"Сканирование завершено.")
            self.log(f"Найдено Good: {self.stats['good']}, Invalid: {self.stats['invalid']}")
            self.status_var.set("Готов")
            self.apply_filter()
            
        except Exception as e:
            self.log(f"Ошибка: {str(e)}")
            messagebox.showerror("Ошибка", f"Ошибка сканирования: {str(e)}")
        finally:
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.progress_var.set(0)
    
    def scan_file(self, file_path):
        try:
            content = FileParser.parse_file(file_path)
            
            extractors = []
            
            if self.cat_crypto.get() or self.cat_seeds.get():
                extractors.append(CryptoExtractor)
            if self.cat_creds.get():
                extractors.append(CredentialExtractor)
            if self.cat_cards.get():
                extractors.append(BankCardExtractor)
            if self.cat_tokens.get():
                extractors.append(APITokenExtractor)
            if self.cat_certs.get():
                extractors.append(CertificateExtractor)
            if self.cat_privatekey.get():
                extractors.append(PrivateKeyExtractor)
            if self.cat_gift.get():
                extractors.append(GiftCardExtractor)
            if self.cat_hashes.get() or self.cat_encoding.get():
                extractors.append(PasswordExtractor)
            if self.cat_accounts.get():
                extractors.append(AccountExtractor)
            
            for extractor_class in extractors:
                results = extractor_class.extract(content)
                for res in results:
                    is_valid = self.validate_result(res)
                    status = 'Good' if is_valid else 'Invalid'
                    
                    if is_valid:
                        self.stats['good'] += 1
                        self.root.after(0, lambda: self.stat_good.set(str(self.stats['good'])))
                    else:
                        self.stats['invalid'] += 1
                        self.root.after(0, lambda: self.stat_invalid.set(str(self.stats['invalid'])))
                    
                    matched_text = res['value']
                    if len(matched_text) > 200:
                        matched_text = matched_text[:200] + "..."
                    
                    result = {
                        'type': res['type'],
                        'category': res['category'],
                        'value': matched_text,
                        'file': os.path.basename(file_path),
                        'path': file_path,
                        'status': status
                    }
                    self.all_results.append(result)
                    self.stats['items_found'] += 1
        
        except Exception as e:
            self.log(f"Ошибка при обработке {os.path.basename(file_path)}: {str(e)}")
    
    def validate_result(self, result):
        value = result.get('value', '')
        result_type = result.get('type', '')
        
        if len(value) < 5:
            return False
        
        if 'CVV' in result_type and len(value) not in [3, 4]:
            return False
        
        if 'Email' in result_type and '@' not in value:
            return False
        
        if 'Base64' in result_type and len(value) < 40:
            return False
        
        return True
    
    def apply_filter(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        filter_value = self.filter_var.get()
        
        for result in self.all_results:
            if filter_value == "Все" or filter_value == result['category']:
                self.tree.insert('', tk.END, values=(
                    result['type'],
                    result['category'],
                    result['value'],
                    result['file'],
                    result.get('status', 'Unknown')
                ))
    
    def clear_results(self):
        self.all_results = []
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.stats = {'files_total': 0, 'files_processed': 0, 'items_found': 0, 'good': 0, 'invalid': 0, 'remaining': 0}
        self.stat_total.set("0")
        self.stat_processed.set("0")
        self.stat_good.set("0")
        self.stat_invalid.set("0")
        self.stat_remaining.set("0")
        self.log("Результаты очищены")
    
    def export(self, format_type):
        if not self.all_results:
            messagebox.showwarning("Предупреждение", "Нет данных для экспорта")
            return
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format_type == 'json':
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json")],
                initialfile=f"scan_results_{timestamp}.json"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.all_results, f, ensure_ascii=False, indent=2)
                self.log(f"Экспорт JSON: {filename}")
        
        elif format_type == 'csv':
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"scan_results_{timestamp}.csv"
            )
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=['type', 'category', 'value', 'file', 'path', 'status'])
                    writer.writeheader()
                    writer.writerows(self.all_results)
                self.log(f"Экспорт CSV: {filename}")
        
        elif format_type == 'txt':
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                initialfile=f"scan_results_{timestamp}.txt"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"МАЛА - Отчёт о сканировании\n")
                    f.write(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"=" * 80 + "\n\n")
                    f.write(f"Статистика:\n")
                    f.write(f"  Всего файлов: {self.stats['files_total']}\n")
                    f.write(f"  Обработано: {self.stats['files_processed']}\n")
                    f.write(f"  Найдено Good: {self.stats['good']}\n")
                    f.write(f"  Найдено Invalid: {self.stats['invalid']}\n")
                    f.write(f"=" * 80 + "\n\n")
                    
                    for result in self.all_results:
                        f.write(f"Тип: {result['type']}\n")
                        f.write(f"Категория: {result['category']}\n")
                        f.write(f"Значение: {result['value']}\n")
                        f.write(f"Файл: {result['file']}\n")
                        f.write(f"Статус: {result.get('status', 'Unknown')}\n")
                        f.write("-" * 80 + "\n")
                self.log(f"Экспорт TXT: {filename}")
    
    def save_logs(self):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = filedialog.asksaveasfilename(
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("Text files", "*.txt")],
            initialfile=f"scan_logs_{timestamp}.log"
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.scan_logs))
            self.log(f"Логи сохранены: {filename}")

def main():
    root = tk.Tk()
    app = SensitiveDataScanner(root)
    root.mainloop()

if __name__ == "__main__":
    main()
