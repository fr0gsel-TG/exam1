"""
Модуль 4: Форма авторизации
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_user_by_login, update_fail_attempts
from captcha import CaptchaPuzzle

class LoginForm:
    def __init__(self, root):
        self.root = root
        self.root.title("Авторизация - Молочный комбинат 'Полесье'")
        self.root.minsize(400, 300)
        self.root.resizable(True, True)
        
        self.captcha_solved = False
        self._build_ui()
        
    def _build_ui(self):
        """Построить интерфейс"""
        # Основной фрейм
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="Информационная система\nучёта заказов",
            font=("Arial", 14, "bold"),
            justify=tk.CENTER
        )
        title_label.pack(pady=(0, 20))
        
        # Группа полей ввода
        input_group = tk.LabelFrame(main_frame, text="Введите данные для входа", padx=10, pady=10)
        input_group.pack(fill=tk.X, pady=10)
        
        # Логин
        tk.Label(input_group, text="Логин:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.login_entry = tk.Entry(input_group, width=30)
        self.login_entry.grid(row=0, column=1, sticky=tk.EW, pady=5, padx=(10, 0))
        self.login_entry.focus()
        
        # Пароль
        tk.Label(input_group, text="Пароль:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.password_entry = tk.Entry(input_group, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky=tk.EW, pady=5, padx=(10, 0))
        self.password_entry.bind('<Return>', lambda e: self.on_login())
        
        input_group.columnconfigure(1, weight=1)
        
        # Капча
        captcha_frame = tk.Frame(main_frame)
        captcha_frame.pack(fill=tk.X, pady=10)
        
        self.captcha_label = tk.Label(
            captcha_frame,
            text="🔒 Капча: Не пройдена",
            fg="red",
            font=("Arial", 9)
        )
        self.captcha_label.pack(side=tk.LEFT)
        
        tk.Button(
            captcha_frame,
            text="Пройти проверку",
            command=self.open_captcha,
            width=15
        ).pack(side=tk.RIGHT)
        
        # Кнопка Войти
        login_btn = tk.Button(
            main_frame,
            text="Войти",
            command=self.on_login,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            height=2
        )
        login_btn.pack(fill=tk.X, pady=(20, 0))
        
        # Настройка TAB order
        self.login_entry.bind('<Tab>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Tab>', lambda e: self.root.focus())
    
    def open_captcha(self):
        """Открыть окно капчи"""
        captcha = CaptchaPuzzle(self.root, on_success=self.on_captcha_success)
        if captcha.create_window():
            self.captcha_solved = True
            self.captcha_label.config(text="✓ Капча: Пройдена", fg="green")
    
    def on_captcha_success(self):
        """Успешное прохождение капчи"""
        self.captcha_solved = True
        self.captcha_label.config(text="✓ Капча: Пройдена", fg="green")
    
    def on_login(self):
        """Обработка входа"""
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()
        
        # Проверка обязательных полей
        if not login or not password:
            messagebox.showwarning(
                "Ошибка ввода",
                "Поля 'Логин' и 'Пароль' обязательны для заполнения.\n"
                "Пожалуйста, заполните все поля."
            )
            return
        
        # Проверка капчи
        if not self.captcha_solved:
            messagebox.showwarning(
                "Проверка не пройдена",
                "Необходимо пройти проверку капчи.\n"
                "Нажмите кнопку 'Пройти проверку'."
            )
            return
        
        # Проверка пользователя в БД
        user = get_user_by_login(login)
        
        if not user:
            messagebox.showerror(
                "Ошибка авторизации",
                "Вы ввели неверный логин или пароль.\n"
                "Пожалуйста, проверьте ещё раз введенные данные."
            )
            return
        
        # user: (id, last_name, first_name, surname, login, password, 
        #        is_blocked, fail_attempts, role_name)
        user_id, last_name, first_name, surname, user_login, user_password, \
        is_blocked, fail_attempts, role_name = user
        
        # Проверка блокировки
        if is_blocked:
            messagebox.showerror(
                "Учетная запись заблокирована",
                "Вы заблокированы. Обратитесь к администратору."
            )
            return
        
        # Проверка пароля
        if user_password != password:
            new_attempts = fail_attempts + 1
            update_fail_attempts(user_id, new_attempts)
            
            if new_attempts >= 3:
                messagebox.showerror(
                    "Блокировка",
                    "Учетная запись заблокирована.\n"
                    "Обратитесь к администратору."
                )
            else:
                messagebox.showerror(
                    "Ошибка авторизации",
                    f"Вы ввели неверный логин или пароль.\n"
                    f"Пожалуйста, проверьте ещё раз введенные данные.\n"
                    f"Осталось попыток: {3 - new_attempts}"
                )
            return
        
        # Успешная авторизация
        messagebox.showinfo(
            "Успех",
            "Вы успешно авторизовались"
        )
        
        # Сброс счетчика попыток
        update_fail_attempts(user_id, 0)
        
        # Открытие главной формы в зависимости от роли
        self.root.destroy()
        self.open_main_form(role_name, user_id, f"{last_name} {first_name}")
    
    def open_main_form(self, role_name, user_id, user_full_name):
        """Открыть главную форму"""
        if role_name == "Администратор":
            from forms.admin_form import AdminForm
            root = tk.Tk()
            app = AdminForm(root, user_id, user_full_name)
            root.mainloop()
        else:
            messagebox.showinfo("Информация", "Добро пожаловать, Пользователь!")