import psycopg2

from datetime import date

from logic.pricing import get_last_month_range, calculate_price
from config import DB_SETTINGS


def connect():
    return psycopg2.connect(**DB_SETTINGS)


def load_products():
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT p.product_id, 
               p.product_name, 
               p.price, 
               p.category, 
               p.manufacturer, 
               p.composition,
               p.description,
               p.image_path, 
               COALESCE(SUM(s.quantity_available), 0)
        FROM products p
        LEFT JOIN stock_items s ON s.product_id = p.product_id
        GROUP BY p.product_id, p.product_name, p.price, p.category, 
                 p.manufacturer, p.composition, p.description, p.image_path
        ORDER BY p.product_id
    """)
    rows = cursor.fetchall()
    connection.close()

    products = []
    for row in rows:
        products.append({
            "id": row[0],
            "name": row[1],
            "price": float(row[2]),
            "category": row[3],
            "manufacturer": row[4],
            "composition": row[5],
            "description": row[6],
            "image": row[7],
            "quantity": int(row[8]),
        })
    return products


def load_ordered_ids():
    first_last_month, first_this_month = get_last_month_range(date.today())
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT DISTINCT oi.product_id
        FROM order_items oi
        JOIN orders o ON o.order_id = oi.order_id
        WHERE o.order_date >= %s AND o.order_date < %s
    """, (first_last_month, first_this_month))
    ordered_ids = {row[0] for row in cursor.fetchall()}
    connection.close()
    return ordered_ids


def load_catalog():
    products = load_products()
    ordered_ids = load_ordered_ids()
    for product in products:
        has_orders = product["id"] in ordered_ids
        product["final_price"] = calculate_price(product["price"], has_orders)
    return products


def find_user_by_login(login):
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT u.user_id, u.last_name, u.first_name, u.middle_name, r.role_name
        FROM users u
        JOIN roles r ON r.role_id = u.role_id
        WHERE u.login = %s
    """, (login,))
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None
    full_name = " ".join(part for part in (row[1], row[2], row[3]) if part)
    return {"id": row[0], "full_name": full_name, "role": row[4]}


def load_product_sizes(product_id):
    connection = connect()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT z.size_id, z.size_value, s.quantity_available
        FROM stock_items s
        JOIN sizes z ON z.size_id = s.size_id
        WHERE s.product_id = %s
        ORDER BY z.size_value
    """, (product_id,))
    rows = cursor.fetchall()
    connection.close()

    sizes = []
    for row in rows:
        sizes.append({"size_id": row[0], "size": float(row[1]), "quantity": row[2]})
    return sizes


def save_order(user_id, items):
    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO orders (order_date, user_id) VALUES (%s, %s) RETURNING order_id",
        (date.today(), user_id),
        )
        order_id = cursor.fetchone()[0]

        for item in items:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, size_id, quantity, price) "
                "VALUES (%s, %s, %s, %s, %s)",
                (order_id, item["product_id"], item["size_id"], item["quantity"], item["price"]),
            )
            cursor.execute(
                "UPDATE stock_items SET quantity_available = quantity_available - %s "
                "WHERE product_id = %s AND size_id = %s AND quantity_available >= %s",
                (item["quantity"], item["product_id"], item["size_id"], item["quantity"]),
            )
            if cursor.rowcount == 0:
                raise ValueError(f"Товара «{item['name']}» не хватает на складе. Уменьшите количество в заказе.")

            connection.commit()
            return order_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()