"""
Модуль 4: Админ-панель управления пользователями
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import (
    get_all_users, get_roles, add_user, update_user, 
    unblock_user, user_exists
)

class AdminForm:
    def __init__(self, root, current_user_id, current_user_name):
        self.root = root
        self.current_user_id = current_user_id
        self.current_user_name = current_user_name
        
        self.root.title(f"Админ-панель - {current_user_name}")
        self.root.minsize(900, 600)
        self.root.geometry("900x600")
        
        self.selected_user_id = None
        self._build_ui()
        self.load_users()
    
    def _build_ui(self):
        """Построить интерфейс"""
        # Верхняя панель
        top_frame = tk.Frame(self.root, bg="#f0f0f0", pady=10)
        top_frame.pack(fill=tk.X)
        
        tk.Label(
            top_frame,
            text=f"Панель администратора: {self.current_user_name}",
            font=("Arial", 12, "bold"),
            bg="#f0f0f0"
        ).pack(side=tk.LEFT, padx=10)
        
        # Кнопки действий
        btn_frame = tk.Frame(top_frame, bg="#f0f0f0")
        btn_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Button(
            btn_frame,
            text="➕ Добавить",
            command=self.add_user_dialog,
            width=12,
            bg="#4CAF50",
            fg="white"
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            btn_frame,
            text="✏️ Изменить",
            command=self.edit_user_dialog,
            width=12,
            bg="#2196F3",
            fg="white"
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            btn_frame,
            text="🔓 Разблокировать",
            command=self.unblock_user,
            width=14,
            bg="#FF9800",
            fg="white"
        ).pack(side=tk.LEFT, padx=2)
        
        tk.Button(
            btn_frame,
            text="🔍 Валидация",
            command=self.open_validation,
            width=12
        ).pack(side=tk.LEFT, padx=2)
        
        # Таблица пользователей
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("id", "last_name", "first_name", "surname", "login", "role", "blocked")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("last_name", text="Фамилия")
        self.tree.heading("first_name", text="Имя")
        self.tree.heading("surname", text="Отчество")
        self.tree.heading("login", text="Логин")
        self.tree.heading("role", text="Роль")
        self.tree.heading("blocked", text="Заблокирован")
        
        self.tree.column("id", width=50)
        self.tree.column("last_name", width=150)
        self.tree.column("first_name", width=150)
        self.tree.column("surname", width=150)
        self.tree.column("login", width=150)
        self.tree.column("role", width=100)
        self.tree.column("blocked", width=100)
        
        # Скроллбары
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Привязка выбора
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
    
    def load_users(self):
        """Загрузить пользователей в таблицу"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        users = get_all_users()
        for user in users:
            user_id, last_name, first_name, surname, login, is_blocked, role_name = user
            blocked_str = "✓ Да" if is_blocked else "✗ Нет"
            self.tree.insert("", tk.END, values=(
                user_id, last_name, first_name, surname, 
                login, role_name or "Не задана", blocked_str
            ))
    
    def on_select(self, event):
        """Обработка выбора строки"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_user_id = item['values'][0]
    
    def add_user_dialog(self):
        """Диалог добавления пользователя"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить пользователя")
        dialog.minsize(350, 300)
        dialog.resizable(False, False)
        dialog.grab_set()
        
        fields = {}
        row = 0
        
        for label_text, field_name in [
            ("Фамилия:", "last_name"),
            ("Имя:", "first_name"),
            ("Отчество:", "surname"),
            ("Логин:", "login"),
            ("Пароль:", "password")
        ]:
            tk.Label(dialog, text=label_text).grid(row=row, column=0, sticky=tk.W, pady=5, padx=10)
            entry = tk.Entry(dialog, width=30)
            entry.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=10)
            fields[field_name] = entry
            row += 1
        
        # Роль
        tk.Label(dialog, text="Роль:").grid(row=row, column=0, sticky=tk.W, pady=5, padx=10)
        roles = get_roles()
        role_combo = ttk.Combobox(dialog, values=[r[1] for r in roles], state="readonly", width=27)
        role_combo.grid(row=row, column=1, sticky=tk.W, pady=5, padx=10)
        role_combo.current(0)
        fields['role_id'] = roles[0][0] if roles else 1
        
        dialog.columnconfigure(1, weight=1)
        
        def save():
            # Проверка на пустые обязательные поля
            if not fields['last_name'].get().strip() or not fields['login'].get().strip():
                messagebox.showerror("Ошибка", "Фамилия и логин обязательны")
                return
            
            # Проверка существования логина
            if user_exists(fields['login'].get().strip()):
                messagebox.showerror(
                    "Ошибка",
                    "Пользователь с таким логином уже существует.\n"
                    "Пожалуйста, выберите другой логин."
                )
                return
            
            try:
                add_user(
                    fields['last_name'].get().strip(),
                    fields['first_name'].get().strip(),
                    fields['surname'].get().strip(),
                    fields['login'].get().strip(),
                    fields['password'].get(),
                    fields['role_id']
                )
                messagebox.showinfo("Успех", "Пользователь успешно добавлен")
                dialog.destroy()
                self.load_users()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось добавить пользователя: {e}")
        
        tk.Button(dialog, text="Сохранить", command=save, bg="#4CAF50", fg="white").grid(
            row=row+1, column=0, columnspan=2, pady=20
        )
    
    def edit_user_dialog(self):
        """Диалог редактирования пользователя"""
        if not self.selected_user_id:
            messagebox.showwarning("Внимание", "Выберите пользователя для редактирования")
            return
        
        # Получаем данные пользователя (упрощенно)
        dialog = tk.Toplevel(self.root)
        dialog.title("Изменить пользователя")
        dialog.minsize(350, 250)
        dialog.resizable(False, False)
        dialog.grab_set()
        
        tk.Label(dialog, text="Функция редактирования", font=("Arial", 11)).pack(pady=20)
        tk.Label(dialog, text=f"ID пользователя: {self.selected_user_id}").pack(pady=5)
        
        tk.Button(
            dialog, 
            text="Закрыть", 
            command=dialog.destroy
        ).pack(pady=20)
    
    def unblock_user(self):
        """Разблокировать пользователя"""
        if not self.selected_user_id:
            messagebox.showwarning("Внимание", "Выберите пользователя для разблокировки")
            return
        
        if messagebox.askyesno("Подтверждение", "Разблокировать выбранного пользователя?"):
            unblock_user(self.selected_user_id)
            messagebox.showinfo("Успех", "Пользователь разблокирован")
            self.load_users()
    
    def open_validation(self):
        """Открыть форму валидации"""
        from forms.validation_form import ValidationForm
        validation_window = tk.Toplevel(self.root)
        ValidationForm(validation_window)