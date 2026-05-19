"""
Модуль 2: Создание базы данных по ER-диаграмме
"""
import sqlite3
import json
import os
from database import DB_PATH

def create_schema():
    """Создать полную схему БД"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tables = [
        # Roles
        """CREATE TABLE IF NOT EXISTS Roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )""",
        
        # Users
        """CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_role INTEGER,
            last_name TEXT NOT NULL,
            first_name TEXT NOT NULL,
            surname TEXT,
            login TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            is_blocked INTEGER DEFAULT 0,
            fail_attempts INTEGER DEFAULT 0,
            FOREIGN KEY (id_role) REFERENCES Roles(id)
        )""",
        
        # Products
        """CREATE TABLE IF NOT EXISTS Products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE,
            price REAL NOT NULL DEFAULT 0
        )""",
        
        # Materials
        """CREATE TABLE IF NOT EXISTS Materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE,
            price REAL NOT NULL DEFAULT 0
        )""",
        
        # Specifications
        """CREATE TABLE IF NOT EXISTS Specifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_product INTEGER NOT NULL,
            id_material INTEGER NOT NULL,
            amount_of_material REAL NOT NULL,
            unit_of_measurement TEXT,
            FOREIGN KEY (id_product) REFERENCES Products(id) ON DELETE CASCADE,
            FOREIGN KEY (id_material) REFERENCES Materials(id) ON DELETE CASCADE,
            UNIQUE(id_product, id_material)
        )""",
        
        # Productions
        """CREATE TABLE IF NOT EXISTS Productions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_product INTEGER NOT NULL,
            date_production TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_of_measurement TEXT,
            FOREIGN KEY (id_product) REFERENCES Products(id)
        )""",
        
        # Companies
        """CREATE TABLE IF NOT EXISTS Companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            inn TEXT UNIQUE,
            address TEXT,
            phone TEXT,
            is_seller INTEGER NOT NULL DEFAULT 0,
            is_buyer INTEGER NOT NULL DEFAULT 0
        )""",
        
        # Orders
        """CREATE TABLE IF NOT EXISTS Orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            order_number TEXT UNIQUE NOT NULL,
            id_company_seller INTEGER,
            id_company_buyer INTEGER,
            FOREIGN KEY (id_company_seller) REFERENCES Companies(id),
            FOREIGN KEY (id_company_buyer) REFERENCES Companies(id)
        )""",
        
        # OrderProducts
        """CREATE TABLE IF NOT EXISTS OrderProducts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_order INTEGER NOT NULL,
            id_product INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_of_measurement TEXT,
            FOREIGN KEY (id_order) REFERENCES Orders(id) ON DELETE CASCADE,
            FOREIGN KEY (id_product) REFERENCES Products(id)
        )"""
    ]
    
    for sql in tables:
        cursor.execute(sql)
    
    # Добавляем роли по умолчанию
    cursor.execute("INSERT OR IGNORE INTO Roles (name) VALUES ('Администратор')")
    cursor.execute("INSERT OR IGNORE INTO Roles (name) VALUES ('Пользователь')")
    
    # Добавляем тестового админа
    cursor.execute("""
        INSERT OR IGNORE INTO Users 
        (last_name, first_name, surname, login, password, id_role, is_blocked, fail_attempts)
        VALUES ('Админ', 'Админ', 'Админович', 'admin', 'admin', 1, 0, 0)
    """)
    
    conn.commit()
    conn.close()
    print("✅ Схема БД создана")

def import_companies_json(json_path):
    """Импортировать компании из JSON"""
    if not os.path.exists(json_path):
        print(f"⚠️ Файл не найден: {json_path}")
        return
    
    with open(json_path, 'r', encoding='utf-8') as f:
        companies = json.load(f)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    inserted = 0
    for c in companies:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO Companies 
                (name, inn, address, phone, is_seller, is_buyer)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                c.get('name', '').strip(),
                c.get('inn', '').strip(),
                c.get('addres', '').strip() or c.get('address', '').strip(),
                c.get('phone', '').strip(),
                1 if c.get('salesman') else 0,
                1 if c.get('buyer') else 0
            ))
            if cursor.rowcount > 0:
                inserted += 1
        except Exception as e:
            continue
    
    conn.commit()
    conn.close()
    print(f"✅ Импортировано компаний: {inserted}")

def insert_sample_data():
    """Добавить тестовые данные из Excel файлов"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Продукция
    products = [
        ('Сметана классическая 15% 540г.', 'НФ-00000006', 89.00),
        ('Сметана классическая 20% 540г.', 'НФ-00000007', 92.00),
        ('Кефир 2,5% 900г.', 'НФ-00000001', 80.00),
        ('Кефир 3,2% 900г.', 'НФ-00000002', 82.00),
        ('Молоко 2,5% 900г.', 'НФ-00000003', 70.00),
        ('Молоко 3,2% 900г.', 'НФ-00000008', 76.00),
    ]
    
    for p in products:
        cursor.execute("""
            INSERT OR IGNORE INTO Products (name, code, price) VALUES (?, ?, ?)
        """, p)
    
    # Материалы
    materials = [
        ('Молоко нормализованное', 'НФ-00000004', 34.00),
        ('Закваска сметанная', 'НФ-00000005', 45.00),
    ]
    
    for m in materials:
        cursor.execute("""
            INSERT OR IGNORE INTO Materials (name, code, price) VALUES (?, ?, ?)
        """, m)
    
    # Спецификации (Сметана 15%)
    cursor.execute("""
        INSERT OR IGNORE INTO Specifications 
        (id_product, id_material, amount_of_material, unit_of_measurement)
        VALUES (1, 1, 0.9, 'кг')
    """)
    cursor.execute("""
        INSERT OR IGNORE INTO Specifications 
        (id_product, id_material, amount_of_material, unit_of_measurement)
        VALUES (1, 2, 0.07, 'кг')
    """)
    
    conn.commit()
    conn.close()
    print("✅ Тестовые данные добавлены")