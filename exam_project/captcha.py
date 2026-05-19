"""
Модуль капчи-пазла (Сетка 2x2)
Механика: Кликните на первый фрагмент, затем на второй — они поменяются местами.
"""
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import os

class CaptchaPuzzle:
    def __init__(self, parent, on_success):
        self.parent = parent
        self.on_success = on_success
        self.is_solved = False
        
        # Пути к изображениям (4 части)
        self.images_dir = os.path.join(os.path.dirname(__file__), "images")
        self.pieces = []
        self.load_images()
        
        # Правильный порядок: 0, 1, 2, 3
        self.correct_order = [0, 1, 2, 3]
        
        # Текущий перемешанный порядок
        self.current_order = self.correct_order.copy()
        random.shuffle(self.current_order)
        
        # Для выделения выбранного элемента
        self.selected_index = None

    def load_images(self):
        """Загружает 4 изображения и ресайзит их под размер пазла"""
        target_size = (150, 150)  # Размер одной ячейки
        
        for i in range(1, 5):
            img_path = os.path.join(self.images_dir, f"captcha_piece_{i}.png")
            if os.path.exists(img_path):
                img = Image.open(img_path)
                img = img.resize(target_size, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.pieces.append(photo)
            else:
                # Заглушка, если картинки нет
                blank = Image.new("RGB", target_size, "lightgray")
                self.pieces.append(ImageTk.PhotoImage(blank))

    def create_window(self):
        """Создает окно капчи с сеткой 2x2"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Соберите картинку (2x2)")
        self.window.resizable(False, False)
        
        # Заголовок
        tk.Label(
            self.window, 
            text="Нажмите на фрагмент, затем на тот,\nс которым хотите его поменять",
            font=("Arial", 10),
            justify=tk.CENTER
        ).pack(pady=10)

        # Контейнер для сетки 2x2
        puzzle_frame = tk.Frame(self.window, bd=2, relief="sunken")
        puzzle_frame.pack(pady=10, padx=10)

        self.buttons = []
        
        # Создаем сетку 2x2
        for i in range(4):
            # Вычисляем row и column (0,0; 0,1; 1,0; 1,1)
            row = i // 2
            col = i % 2
            
            btn = tk.Button(
                puzzle_frame,
                width=150,
                height=150,
                image=self.pieces[self.current_order[i]],
                command=lambda idx=i: self.on_piece_click(idx)
            )
            btn.grid(row=row, column=col, padx=2, pady=2)
            self.buttons.append(btn)

        # Кнопки управления
        btn_frame = tk.Frame(self.window)
        btn_frame.pack(pady=15)

        tk.Button(
            btn_frame,
            text="✓ Готово / Проверить",
            command=self.check_solution,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=20
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            btn_frame,
            text="✗ Отмена",
            command=self.window.destroy,
            bg="#F44336",
            fg="white",
            font=("Arial", 10),
            width=15
        ).pack(side=tk.LEFT, padx=10)

        # Блокируем основное окно
        self.window.grab_set()
        self.parent.wait_window(self.window)
        
        return self.is_solved

    def on_piece_click(self, index):
        """Логика обмена фрагментов по клику"""
        
        # Если ничего не выбрано — выбираем текущий
        if self.selected_index is None:
            self.selected_index = index
            # Визуально выделяем (меняем рамку)
            self.buttons[index].config(bd=5, relief="groove")
        else:
            # Если уже выбрано — меняем местами
            # Возвращаем рамку предыдущему выбранному
            self.buttons[self.selected_index].config(bd=1, relief="raised")
            
            # Обмен в массиве
            self.current_order[self.selected_index], self.current_order[index] = \
            self.current_order[index], self.current_order[self.selected_index]
            
            # Обновляем картинки на кнопках
            self.update_grid()
            
            # Сбрасываем выбор
            self.selected_index = None

    def update_grid(self):
        """Обновляет изображения на кнопках согласно current_order"""
        for i, btn in enumerate(self.buttons):
            # Берем ID картинки из перемешанного массива
            piece_id = self.current_order[i]
            btn.config(image=self.pieces[piece_id])

    def check_solution(self):
        """Проверяет, собрана ли картинка"""
        if self.current_order == self.correct_order:
            self.is_solved = True
            messagebox.showinfo("Успех", "Картинка собрана верно!", parent=self.window)
            self.window.destroy()
            if self.on_success:
                self.on_success()
        else:
            messagebox.showwarning("Ошибка", "Картинка собрана неверно. Попробуйте еще раз.", parent=self.window)
            # Можно перемешать заново или оставить как есть (по желанию)
            # self.shuffle_again() 