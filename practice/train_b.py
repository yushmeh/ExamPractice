'''Ступень B: база данных (train_b.py, каждая функция по шагам «подключиться, курсор, запрос, забрать, закрыть»)'''
import psycopg2

from config import DB_SETTINGS


'''1. count_products() возвращает число товаров. Ответ: 31.'''
def count_products():
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT COUNT(*) FROM products
    """)
    count = cur.fetchone()[0]
    conn.close()
    return count


'''2. count_users_by_role() возвращает словарь «роль: количество». 
Ответ: Администратор 4, Менеджер 7, Авторизованный пользователь 9.'''
def count_users_by_role():
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT r.role_name, COUNT(u.role_id)
        FROM roles r
        JOIN users u ON u.role_id = r.role_id
        GROUP BY r.role_name
    """)
    rows = cur.fetchall()
    conn.close()
    return ", ".join(f"{row[0]}: {row[1]}" for row in rows) # подсмотрела


'''3. find_products_by_category(category) с параметром через %s. 
«Детская обувь» даёт 9 товаров, несуществующая категория даёт пустой список.'''
def find_products_by_category(category):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT p.product_name
        FROM products p
        WHERE p.category = %s 
    """, (category,))
    rows = cur.fetchall()
    conn.close()
    return "\n".join(f"{row[0]}" for row in rows) # подсмотрела


'''4. find_products_dearer_than(min_price) возвращает названия. 
Для 10000 ответ: 10 товаров.'''
def find_products_dearer_than(min_price):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE price > %s
    """, (min_price,)) # подсмотрела
    count = cur.fetchone()[0]
    conn.close()
    return f"{count} товаров"


'''5. get_total_pairs() возвращает общее число пар на складе (1274), и 
вторая функция get_pairs_by_category(category): для «Детской обуви» 306.'''
def get_total_pairs():
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(st.quantity_available)
        FROM stock_items st
    """)
    count = cur.fetchone()[0]
    conn.close()
    return count


def get_pairs_by_category(category):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(st.quantity_available)
        FROM stock_items st 
        JOIN products p ON p.product_id = st.product_id
        WHERE p.category = %s 
    """, (category,))
    count = cur.fetchone()[0]
    conn.close()
    return count


'''6. load_orders() возвращает заказы с номером, датой и ФИО клиента (нужен JOIN). Ответ: 10 заказов.'''
def load_orders():
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT o.order_id, o.order_date, u.last_name, u.first_name, u.middle_name
        FROM orders o
        JOIN users u ON u.user_id = o.user_id
    """)
    rows = cur.fetchall()
    conn.close()
    return "\n".join(f"Номер заказа: {row[0]}, дата: {row[1]}, "
                     f"ФИО заказчика: {row[2]} {row[3]} {row[4]}" for row in rows) # подсмотрела


'''7. get_order_total(order_id) считает сумму позиций заказа в базе. 
Сумма по всем 10 заказам должна быть 341770.00.'''
def get_order_total(order_id):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT SUM(oi.price * oi.quantity)
        FROM order_items oi
        WHERE oi.order_id = %s
    """, (order_id,))
    count = cur.fetchall()
    conn.close()
    return count


'''8. add_user(...) вставляет пользователя (нужен commit). После вызова пользователей 21. 
Повторный вызов с тем же логином должен не упасть, а вернуть False (ловится ошибка уникального логина). 
Потом напишите delete_user(login) и верните число 20.'''
def add_user(first_name, last_name, middle_name, login, role_id):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO users (first_name, last_name, middle_name, login, role_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (first_name, last_name, middle_name, login, role_id))
        conn.commit()
        return True
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        return False
    finally:
        conn.close()


def delete_user(login):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        DELETE FROM users
        WHERE login = %s
    """, (login,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted


'''9. update_quantity(product_id, size_id, new_quantity) меняет остаток. 
Проверьте SELECT-ом до и после и верните прежнее значение.'''
def update_quantity(product_id, size_id, new_quantity):
    conn = psycopg2.connect(**DB_SETTINGS)
    cur = conn.cursor()
    cur.execute("""
        SELECT quantity_available
        FROM stock_items
        WHERE product_id = %s AND size_id = %s
    """, (product_id, size_id))
    old_quantity = cur.fetchone()[0]

    cur.execute("""
        UPDATE stock_items
        SET quantity_available = %s
        WHERE product_id = %s AND size_id = %s
    """, (new_quantity, product_id, size_id))
    conn.commit()

    cur.execute("""
        SELECT quantity_available
        FROM stock_items
        WHERE product_id = %s AND size_id = %s
    """, (product_id, size_id))
    new_check = cur.fetchone()[0]
    conn.close()

    return old_quantity, new_check # подсмотрела


if __name__ == "__main__":
    print(count_products())
    print(count_users_by_role())
    print(find_products_by_category("Детская обувь"))
    print(find_products_dearer_than(10000))
    print(get_total_pairs())
    print(get_pairs_by_category("Детская обувь"))
    print(load_orders())
    print(get_order_total(2))
    print(add_user("Фураева", "Кристина", "Михайловна", "furaevakm", "3"))
    print(delete_user("furaevakm"))
    print(update_quantity("12", "2", "123"))