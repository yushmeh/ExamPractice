# ---------Файл с тренировкой python, пишу все сама, но могу подглядеть некоторые моменты---------
'''Ступень A: логика без базы данных (по 5–15 минут, train_a.py)'''
'''1. format_price(price) возвращает строку с двумя знаками и знаком рубля. 
format_price(1642.5) даёт "1642.50 ₽"'''

def format_price(price):
    return(f"{price:.2f} ₽")


'''2. get_full_name(last, first, middle) склеивает ФИО через пробел. 
Если отчества нет (None или пустая строка), лишнего пробела быть не должно. 
("Иванов", "Иван", None) даёт "Иванов Иван"'''

def get_full_name(last, first, middle):
    if middle is None:
        return(f"{last} {first}")
    else:
        return(f"{last} {first} {middle}")


'''3. get_order_total(items) принимает список словарей с ключами quantity и price, возвращает сумму. 
Для [{2, 1000.0}, {1, 500.5}] ответ 2500.5.'''
items = [
    {"quantity": 2, "price": 1000.0},
    {"quantity": 1, "price": 500.5}
]

def get_order_total(items):
    total_price = 0
    for item in items:
        total_price += item["quantity"] * item["price"] # подсмотрела
    return total_price


'''4. check_quantity(text.png, available) возвращает текст ошибки или None, если всё в порядке. 
Ошибки для: пустой строки, "0", "abc", "-3", а также "5" при available=3. 
Случай "2" при available=3 ошибкой не считается.'''

def check_quantity(text, available):
    if text == "":
        return "Поле количества пустое.\nВыберите количество, например 1."

    quantity = to_int(text) # подсмотрела
    if quantity is None:
        return "Количество должно быть целым числом.\nВведите число, например 2."
    if quantity < 1:
        return "Количество должно быть больше нуля.\nВведите число от 1."
    if quantity > available:
        return f"Столько пар нет в наличии.\nДоступно: {available}"
    return None


'''5. count_low_stock(catalog) считает, сколько товаров с количеством не больше 3 (используйте свою is_low_stock). 
Составьте тестовый список из четырёх словарей и проверьте.'''

catalog = [
    {"name": "Крооссовки", "category": "Детская обувь", "quantity": 5},
    {"name": "Ботинки", "category": "Мужская обувь", "quantity": 3},
    {"name": "Сапоги", "category": "Детская обувь", "quantity": 2},
    {"name": "Туфли", "category": "Женская обувь", "quantity": 0}
]

def count_low_stock(catalog):
    count = 0
    for item in catalog:
        if item["quantity"] <= 3:
            count += 1
    return count


'''6. group_by_category(catalog) возвращает словарь «категория: список товаров». 
Проверка на реальных данных будет позже: категорий 3, товаров 9, 13 и 9.'''

def group_by_category(catalog):
    grouped = {}
    for item in catalog:
        category = item["category"]
        if category not in grouped:
            grouped[category] = [] # подсмотрела
        grouped[category].append(item)
    return grouped

# ИЛИ
# def group_by_category(catalog):
    grouped = {}
    for product in catalog:
        grouped.setdefault(product["category"], []).append(product)
    return grouped


'''7. to_int(text.png) возвращает число или None, если из текста число не получилось (нужен try/except). 
"42" даёт 42, "abc" и "" дают None.'''

def to_int(text):
    try:
        return int(text)
    except ValueError:
        return None

print(format_price(1642))
print(get_full_name("Степанов", "Родион", None))
print(get_full_name("Степанов", "Родион", "Борисович"))
print(get_order_total(items))
print(check_quantity(3, 3))
print(count_low_stock(catalog))
print(group_by_category(catalog))
print(to_int("4a"))

print(check_quantity("", 3) is not None)
print(check_quantity("0", 3) is not None)
print(check_quantity("abc", 3) is not None)
print(check_quantity("-3", 3) is not None)
print(check_quantity("5", 3) is not None)
print(check_quantity("2", 3) is None)