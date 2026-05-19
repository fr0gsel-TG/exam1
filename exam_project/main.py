"""
Главный файл запуска приложения
Молочный комбинат "Полесье"
"""
import tkinter as tk
import sys
import os

# Добавляем корневую директорию в path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schema import create_schema, import_companies_json, insert_sample_data

def init_database():
    """Инициализировать базу данных"""
    print("🔄 Инициализация базы данных...")
    create_schema()
    insert_sample_data()
    
    # Импорт компаний из JSON
    json_path = os.path.join(os.path.dirname(__file__), "Заказчики.json")
    import_companies_json(json_path)
    
    print("✅ База данных готова")

def main():
    """Точка входа в приложение"""
    # Инициализация БД
    init_database()
    
    # Создание главного окна
    root = tk.Tk()
    
    # Импорт формы входа
    from forms.login_form import LoginForm
    
    # Запуск формы входа
    app = LoginForm(root)
    
    # Запуск главного цикла
    root.mainloop()

if __name__ == "__main__":
    main()