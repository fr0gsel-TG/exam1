"""
Модуль 3: SQL запросы
"""
from database import get_connection

def get_order_total_cost(order_id):
    """
    Рассчитать полную стоимость заказа с учетом:
    - количества продукции в заказе
    - стоимости материалов × норма расхода
    """
    conn = get_connection()
    cursor = conn.execute("""
        SELECT 
            op.id_order,
            SUM(op.quantity * sp.amount_of_material * m.price) AS total_cost
        FROM OrderProducts op
        JOIN Specifications sp ON op.id_product = sp.id_product
        JOIN Materials m ON sp.id_material = m.id
        WHERE op.id_order = ?
        GROUP BY op.id_order
    """, (order_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return result[1] if result and result[1] else 0.0