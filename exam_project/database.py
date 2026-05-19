"""
Модуль работы с базой данных SQLite
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")

def get_connection():
    """Получить соединение с БД"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_user_by_login(login):
    """Получить пользователя по логину"""
    conn = get_connection()
    cursor = conn.execute("""
        SELECT u.id, u.last_name, u.first_name, u.surname, u.login, 
               u.password, u.is_blocked, u.fail_attempts, r.name as role_name
        FROM Users u
        LEFT JOIN Roles r ON u.id_role = r.id
        WHERE u.login = ?
    """, (login,))
    user = cursor.fetchone()
    conn.close()
    return user

def update_fail_attempts(user_id, attempts):
    """Обновить счетчик неудачных попыток"""
    conn = get_connection()
    is_blocked = 1 if attempts >= 3 else 0
    conn.execute("""
        UPDATE Users 
        SET fail_attempts = ?, is_blocked = ?
        WHERE id = ?
    """, (attempts, is_blocked, user_id))
    conn.commit()
    conn.close()

def unblock_user(user_id):
    """Разблокировать пользователя"""
    conn = get_connection()
    conn.execute("""
        UPDATE Users 
        SET is_blocked = 0, fail_attempts = 0
        WHERE id = ?
    """, (user_id,))
    conn.commit()
    conn.close()

def user_exists(login):
    """Проверить существование пользователя"""
    conn = get_connection()
    cursor = conn.execute("SELECT id FROM Users WHERE login = ?", (login,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def add_user(last_name, first_name, surname, login, password, role_id):
    """Добавить нового пользователя"""
    conn = get_connection()
    conn.execute("""
        INSERT INTO Users (last_name, first_name, surname, login, password, id_role, is_blocked, fail_attempts)
        VALUES (?, ?, ?, ?, ?, ?, 0, 0)
    """, (last_name, first_name, surname, login, password, role_id))
    conn.commit()
    conn.close()

def update_user(user_id, last_name, first_name, surname, role_id):
    """Обновить данные пользователя"""
    conn = get_connection()
    conn.execute("""
        UPDATE Users 
        SET last_name = ?, first_name = ?, surname = ?, id_role = ?
        WHERE id = ?
    """, (last_name, first_name, surname, role_id, user_id))
    conn.commit()
    conn.close()

def get_all_users():
    """Получить всех пользователей"""
    conn = get_connection()
    cursor = conn.execute("""
        SELECT u.id, u.last_name, u.first_name, u.surname, u.login, 
               u.is_blocked, r.name as role_name
        FROM Users u
        LEFT JOIN Roles r ON u.id_role = r.id
    """)
    users = cursor.fetchall()
    conn.close()
    return users

def get_roles():
    """Получить все роли"""
    conn = get_connection()
    cursor = conn.execute("SELECT id, name FROM Roles")
    roles = cursor.fetchall()
    conn.close()
    return roles