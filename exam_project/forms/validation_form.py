"""
Модуль 6: Валидация данных клиента
"""
import tkinter as tk
from tkinter import ttk, messagebox
import re
import urllib.request
import json

class ValidationForm:
    def __init__(self, root):
        self.root = root
        self.root.title("Валидация данных клиента")
        self.root.minsize(700, 500)
        self.root.geometry("700x500")
        
        self.api_url = "http://localhost:4444/TransferSimulator/fullName"
        self.use_mock = True  # Для оффлайн-режима
        self.mock_response = {"fullName": "Иванов Иван Иванович"}
        
        self._build_ui()
    
    def _build_ui(self):
        """Построить интерфейс"""
        # Панель кнопок
        btn_frame = tk.Frame(self.root, pady=10)
        btn_frame.pack(fill=tk.X)
        
        tk.Button(
            btn_frame,
            text="📥 Получить данные",
            command=self.fetch_data,
            width=18,
            bg="#2196F3",
            fg="white"
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="✅ Проверить ФИО",
            command=self.validate_fio,
            width=18,
            bg="#4CAF50",
            fg="white"
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="💾 Сохранить в ТестКейс",
            command=self.save_to_testcase,
            width=20,
            bg="#FF9800",
            fg="white"
        ).pack(side=tk.RIGHT, padx=5)
        
        # Поле ФИО
        fio_frame = tk.LabelFrame(self.root, text="ФИО клиента", padx=10, pady=10)
        fio_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.fio_entry = tk.Entry(fio_frame, font=("Arial", 12), width=50)
        self.fio_entry.pack(fill=tk.X)
        
        # Результат валидации
        self.result_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 10, "bold"),
            fg="blue",
            justify=tk.LEFT
        )
        self.result_label.pack(padx=10, pady=5)
        
        # Таблица тест-кейсов
        tc_frame = tk.LabelFrame(self.root, text="Тест-кейсы", padx=10, pady=10)
        tc_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("action", "expected", "result")
        self.tc_table = ttk.Treeview(tc_frame, columns=columns, show="headings", height=8)
        
        self.tc_table.heading("action", text="Действие")
        self.tc_table.heading("expected", text="Ожидаемый результат")
        self.tc_table.heading("result", text="Результат")
        
        self.tc_table.column("action", width=250)
        self.tc_table.column("expected", width=300)
        self.tc_table.column("result", width=150)
        
        # Скроллбар
        vsb = ttk.Scrollbar(tc_frame, orient="vertical", command=self.tc_table.yview)
        self.tc_table.configure(yscrollcommand=vsb.set)
        
        self.tc_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Заполняем тест-кейсы
        self.fill_test_cases()
    
    def fill_test_cases(self):
        """Заполнить таблицу тест-кейсами"""
        test_cases = [
            ("Валидация: только кириллица, пробелы, дефисы", 
             "ФИО содержит только допустимые символы", ""),
            ("Валидация: 2-3 слова, длина 2-50 символов", 
             "ФИО состоит из 2-3 слов, общая длина 2-50 символов", "")
        ]
        
        for action, expected, _ in test_cases:
            self.tc_table.insert("", tk.END, values=(action, expected, ""))
    
    def fetch_data(self):
        """Получить данные из API"""
        try:
            if self.use_mock:
                data = self.mock_response
            else:
                with urllib.request.urlopen(self.api_url, timeout=5) as response:
                    data = json.loads(response.read().decode('utf-8'))
            
            fio = data.get('fullName', '')
            self.fio_entry.delete(0, tk.END)
            self.fio_entry.insert(0, fio)
            
            self.result_label.config(text="✓ Данные получены", fg="green")
            
        except Exception as e:
            messagebox.showerror("Ошибка API", f"Не удалось получить данные:\n{e}")
            self.result_label.config(text="✗ Ошибка получения данных", fg="red")
    
    def validate_fio(self):
        """Проверить ФИО по критериям"""
        fio = self.fio_entry.get().strip()
        errors = []
        passed_tests = []
        
        # Критерий 1: только кириллица, пробелы, дефисы
        if re.match(r'^[а-яА-ЯёЁ\s\-]+$', fio):
            passed_tests.append("✓ Только кириллица")
        else:
            errors.append("✗ Содержит запрещенные символы")
        
        # Критерий 2: 2-3 слова, длина 2-50
        words = [w for w in fio.split() if w]
        if 2 <= len(fio) <= 50 and 2 <= len(words) <= 3:
            passed_tests.append("✓ 2-3 слова, длина 2-50")
        else:
            errors.append("✗ Должно быть 2-3 слова, длина 2-50 символов")
        
        # Обновляем результат
        if not errors:
            result_text = "✓ Валидация пройдена\n" + "\n".join(passed_tests)
            self.result_label.config(text=result_text, fg="green")
            status = "Пройдено"
        else:
            result_text = "✗ Валидация не пройдена\n" + "\n".join(errors)
            self.result_label.config(text=result_text, fg="red")
            status = "Не пройдено"
        
        # Обновляем таблицу
        for item in self.tc_table.get_children():
            values = self.tc_table.item(item)["values"]
            if not values[2]:  # Пустой результат
                new_values = list(values)
                new_values[2] = status
                self.tc_table.item(item, values=new_values)
                break
        
        return len(errors) == 0
    
    def save_to_testcase(self):
        """Сохранить результаты в файл"""
        try:
            with open("ТестКейс_результат.txt", "w", encoding="utf-8") as f:
                f.write("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ ВАЛИДАЦИИ ФИО\n")
                f.write("=" * 60 + "\n\n")
                
                for item in self.tc_table.get_children():
                    action, expected, result = self.tc_table.item(item)["values"]
                    f.write(f"Действие: {action}\n")
                    f.write(f"Ожидаемый результат: {expected}\n")
                    f.write(f"Результат: {result}\n")
                    f.write("-" * 40 + "\n")
                
                f.write(f"\nПроверенное ФИО: {self.fio_entry.get()}\n")
                f.write(f"Статус: {self.result_label.cget('text')}\n")
            
            messagebox.showinfo("Сохранено", "Результаты сохранены в 'ТестКейс_результат.txt'")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")