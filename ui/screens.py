import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from config import (APP_NAME, COLOR_ACCENT, COLOR_ADDITIONAL, COLOR_LOW_STOCK, COLOR_MAIN,
                    FONT_NAME, ICON_PATH, LOGO_PATH, SORT_ASC, SORT_DESC, SORT_NONE)
from logic.catalog import filter_and_sort, get_categories
from logic.database import find_user_by_login, load_catalog, load_product_sizes, save_order
from logic.pricing import is_low_stock
from ui.pictures import load_picture


state = {
    "window": None,
    "user": None,
    "order": [],
}


# ---------------------------------------------------------------- общие мелочи

def format_size(size):
    """38.0 -> '38', а 36.5 остаётся '36.5' (так размеры выглядят привычнее)."""
    return f"{size:g}"


def is_digits_or_empty(new_text):
    """Разрешаем вводить в поле только цифры. Пустое поле тоже можно, чтобы стирать."""
    return new_text == "" or new_text.isdecimal()


def make_accent_button(parent, text, command):
    """Кнопка целевого действия: по руководству по стилю выделяется цветом #70B2AF."""
    return tk.Button(parent, text=text, command=command, bg=COLOR_ACCENT)


def start_app():
    window = tk.Tk()
    window.geometry("900x650")
    window.configure(bg=COLOR_MAIN)
    window.option_add("*Font", (FONT_NAME, 11))   # шрифт Calibri для всех виджетов
    try:
        window.iconbitmap(ICON_PATH)
    except Exception:
        pass   # без иконки приложение прекрасно работает, поэтому ошибку не показываем
    state["window"] = window
    show_login()
    window.mainloop()   # держит окно открытым; всё, что ниже этой строки, выполнится после закрытия


def clear_window(title):
    """Стирает старый экран и ставит заголовок окна для нового."""
    window = state["window"]
    # прокрутка колесом была привязана к списку старого экрана, а он сейчас удалится
    window.unbind_all("<MouseWheel>")
    for widget in window.winfo_children():
        widget.destroy()
    window.title(f"{APP_NAME} - {title}")


def build_header(page_title, back_text=None, back_command=None):
    """Шапка экрана: логотип слева, заголовок, справа ФИО и (если нужна) кнопка «Назад»."""
    header = tk.Frame(state["window"], bg=COLOR_ADDITIONAL)
    header.pack(fill="x")

    try:
        logo = Image.open(LOGO_PATH)
        # высоту задаём 60, ширину ВЫЧИСЛЯЕМ по пропорции: так логотип не искажается
        scale_ratio = 60 / logo.height
        logo = logo.resize((int(logo.width * scale_ratio), 60))
        logo_photo = ImageTk.PhotoImage(logo)
        logo_label = tk.Label(header, image=logo_photo, bg=COLOR_ADDITIONAL)
        logo_label.image = logo_photo   # без этой строки tkinter «забудет» картинку и она пропадёт
        logo_label.pack(side="left", padx=10, pady=5)
    except Exception:
        pass   # нет логотипа - показываем шапку без него

    tk.Label(header, text=page_title, bg=COLOR_ADDITIONAL,
             font=(FONT_NAME, 20, "bold")).pack(side="left", padx=10)

    # Справа: что упаковали первым, то стоит самым правым. Первым идёт ФИО (правый верхний угол).
    if state["user"] is not None:
        user_text = state["user"]["full_name"]
    else:
        user_text = "Гость"
    tk.Label(header, text=user_text, bg=COLOR_ADDITIONAL).pack(side="right", padx=10)
    if back_command is not None:
        tk.Button(header, text=back_text, command=back_command).pack(side="right", padx=10)


def build_scroll_area(parent):
    """Область с прокруткой. Возвращает внутренний Frame, в который кладём карточки."""
    container = tk.Frame(parent, bg=COLOR_MAIN)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container, bg=COLOR_MAIN, highlightthickness=0)
    scrollbar = tk.Scrollbar(container, command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    list_frame = tk.Frame(canvas, bg=COLOR_MAIN)
    canvas.create_window((0, 0), window=list_frame, anchor="nw", width=860)

    def update_scroll_region(event):
        # сообщаем холсту, насколько длинным стал список
        canvas.configure(scrollregion=canvas.bbox("all"))

    def scroll_with_mouse_wheel(event):
        canvas.yview_scroll(int(-event.delta / 120), "units")

    list_frame.bind("<Configure>", update_scroll_region)
    canvas.bind_all("<MouseWheel>", scroll_with_mouse_wheel)
    return list_frame


def bind_click_recursively(widget, handler):
    """Нажатие на ЛЮБУЮ часть карточки (рамку, картинку, текст) вызывает handler."""
    widget.bind("<Button-1>", handler)
    for child in widget.winfo_children():
        bind_click_recursively(child, handler)


# ---------------------------------------------------------------- экран 1: вход

def show_login():
    clear_window("Вход")
    state["user"] = None
    state["order"] = []   # при новом входе заказ начинаем с нуля
    window = state["window"]
    build_header("Вход в систему")

    tk.Label(window, text="Введите логин", bg=COLOR_MAIN).pack(pady=(60, 10))
    login_entry = tk.Entry(window, width=30)
    login_entry.pack()

    def on_login_click():
        log_in(login_entry.get())

    make_accent_button(window, "Войти", on_login_click).pack(pady=15)
    tk.Button(window, text="Продолжить как гость", command=show_catalog).pack()


def log_in(login_text):
    """Проверяет логин. Пароль не нужен (так сказано в задании)."""
    login = login_text.strip()   # strip убирает случайные пробелы по краям
    if not login:
        messagebox.showwarning("Вход", "Поле логина пустое.\nВведите логин и нажмите «Войти».")
        return   # return прерывает функцию: дальше идти нельзя

    try:
        user = find_user_by_login(login)
    except Exception as error:
        # база недоступна или запрос упал: сообщаем, но программа продолжает работать
        messagebox.showerror(
            "Ошибка базы данных",
            "Не удалось проверить логин.\nПроверьте, что база данных запущена, и повторите попытку."
            f"\n\nПодробности: {error}")
        return

    if user is None:
        messagebox.showerror(
            "Ошибка входа",
            "Пользователь с таким логином не найден.\nПроверьте логин и повторите ввод.")
        return

    state["user"] = user
    show_catalog()


def log_out():
    # необратимое действие (заказ пропадёт) - предупреждаем и спрашиваем подтверждение
    if state["order"] and not messagebox.askyesno(
            "Выход", "В заказе есть несохранённые позиции.\nВыйти и потерять их?"):
        return
    show_login()


# ---------------------------------------------------------------- экран 2: каталог

def show_catalog():
    clear_window("Каталог товаров")
    window = state["window"]
    build_header("Каталог товаров", "Выйти", log_out)

    try:
        # каждый раз берём СВЕЖИЕ данные из БД: поэтому после оформления заказа остатки обновятся сами
        catalog = load_catalog()
    except Exception as error:
        messagebox.showerror(
            "Ошибка базы данных",
            f"Не удалось загрузить каталог.\nПроверьте, что база данных запущена.\n\nПодробности: {error}")
        catalog = []

    # Панель поиска, фильтра и сортировки. Виджеты создаём всегда, но показываем (pack)
    # только вошедшему пользователю: гостю по заданию они не нужны.
    controls = tk.Frame(window, bg=COLOR_MAIN)
    tk.Label(controls, text="Поиск:", bg=COLOR_MAIN).pack(side="left", padx=(10, 2))
    search_entry = tk.Entry(controls, width=25)
    search_entry.pack(side="left")
    category_box = ttk.Combobox(controls, values=get_categories(catalog), state="readonly", width=20)
    category_box.current(0)   # выбран первый пункт - «Все категории»
    category_box.pack(side="left", padx=10)
    sort_box = ttk.Combobox(controls, values=[SORT_NONE, SORT_ASC, SORT_DESC], state="readonly", width=20)
    sort_box.current(0)
    sort_box.pack(side="left")

    if state["user"] is not None:
        controls.pack(fill="x", pady=8)
        order_text = f"Заказ ({len(state['order'])})"
        make_accent_button(controls, order_text, show_order).pack(side="right", padx=10)

    list_frame = build_scroll_area(window)

    def refresh_list(event=None):
        """Перерисовывает карточки по ТЕКУЩИМ значениям поиска, категории и сортировки."""
        for widget in list_frame.winfo_children():
            widget.destroy()
        products = filter_and_sort(catalog, search_entry.get(), category_box.get(), sort_box.get())
        if not products:
            tk.Label(list_frame, text="Товары не найдены.\nИзмените условия поиска или фильтра.",
                     bg=COLOR_MAIN).pack(pady=30)
        for product in products:
            create_card(list_frame, product)

    # «Реальное время»: при каждой нажатой клавише или выбранном пункте сразу перерисовываем
    search_entry.bind("<KeyRelease>", refresh_list)
    category_box.bind("<<ComboboxSelected>>", refresh_list)
    sort_box.bind("<<ComboboxSelected>>", refresh_list)
    refresh_list()   # первая отрисовка


def create_card(parent, product):
    """Одна карточка товара: картинка слева, текст по центру, цена справа."""
    if is_low_stock(product["quantity"]):
        background = COLOR_LOW_STOCK
    else:
        background = COLOR_MAIN

    card = tk.Frame(parent, bg=background, highlightbackground="black", highlightthickness=1)
    card.pack(fill="x", padx=10, pady=5)

    # колонка 0: картинка (ссылку на неё надо сохранить, иначе картинка пропадёт)
    photo = load_picture(product["image"])
    picture_label = tk.Label(card, image=photo, bg=background)
    picture_label.image = photo
    picture_label.grid(row=0, column=0, padx=10, pady=10)

    # колонка 1: три строки текста друг под другом
    text_frame = tk.Frame(card, bg=background)
    text_frame.grid(row=0, column=1, sticky="w")
    tk.Label(text_frame, text=f"{product['manufacturer']} | {product['name']}",
             bg=background, font=(FONT_NAME, 12, "bold")).pack(anchor="w")
    tk.Label(text_frame, text=f"Категория: {product['category']}", bg=background).pack(anchor="w")
    tk.Label(text_frame, text=f"Количество: {product['quantity']} пар", bg=background).pack(anchor="w")
    tk.Label(text_frame, text=f"Состав: {product['composition']}", bg=background).pack(anchor="w")

    # колонка 2: цена со скидкой
    tk.Label(card, text=f"{product['final_price']:.2f} ₽", bg=background,
             font=(FONT_NAME, 16, "bold")).grid(row=0, column=2, padx=20)
    card.grid_columnconfigure(1, weight=1)   # средняя колонка растягивается, цена уходит вправо

    def on_card_click(event):
        show_product(product)

    # открывать товар по нажатию может только вошедший пользователь (гость каталог только смотрит)
    if state["user"] is not None:
        bind_click_recursively(card, on_card_click)   # вызываем ПОСЛЕ создания всех частей карточки


# ---------------------------------------------------------------- экран 3: товар

def show_product(product):
    clear_window("Просмотр товара")
    window = state["window"]
    build_header("Просмотр товара", "Назад", show_catalog)

    try:
        sizes = load_product_sizes(product["id"])   # актуальные размеры и остатки из БД
    except Exception as error:
        messagebox.showerror(
            "Ошибка базы данных",
            f"Не удалось загрузить размеры товара.\nПопробуйте открыть товар ещё раз.\n\nПодробности: {error}")
        show_catalog()
        return

    all_sizes_text = ", ".join(format_size(item["size"]) for item in sizes)
    available_sizes = [item for item in sizes if item["quantity"] > 0]   # только те, что можно заказать
    available_text = ", ".join(
        f"{format_size(item['size'])} ({item['quantity']} пар)" for item in available_sizes)

    body = tk.Frame(window, bg=COLOR_MAIN)
    body.pack(fill="both", expand=True, padx=20, pady=15)

    photo = load_picture(product["image"], size=(250, 200))
    picture_label = tk.Label(body, image=photo, bg=COLOR_MAIN)
    picture_label.image = photo
    picture_label.pack(side="left", anchor="n", padx=(0, 20))

    info = tk.Frame(body, bg=COLOR_MAIN)
    info.pack(side="left", anchor="n")
    tk.Label(info, text=f"{product['manufacturer']} | {product['name']}", bg=COLOR_MAIN,
             font=(FONT_NAME, 16, "bold"), wraplength=520, justify="left").pack(anchor="w")
    tk.Label(info, text=f"Категория: {product['category']}", bg=COLOR_MAIN).pack(anchor="w", pady=2)
    tk.Label(info, text=f"Цена: {product['final_price']:.2f} ₽", bg=COLOR_MAIN,
             font=(FONT_NAME, 14, "bold")).pack(anchor="w", pady=2)
    tk.Label(info, text=f"Состав: {product['composition']}", bg=COLOR_MAIN,
             wraplength=520, justify="left").pack(anchor="w", pady=2)
    tk.Label(info, text=f"Описание: {product['description'] or '-'}", bg=COLOR_MAIN,
             wraplength=520, justify="left").pack(anchor="w", pady=2)
    tk.Label(info, text=f"Размерный ряд: {all_sizes_text}", bg=COLOR_MAIN,
             wraplength=520, justify="left").pack(anchor="w", pady=2)

    if not available_sizes:
        tk.Label(info, text="Нет в наличии: заказать эту модель сейчас нельзя.", bg=COLOR_MAIN,
                 fg="red").pack(anchor="w", pady=10)
        return   # дальше (выбор размера и кнопка) не нужны

    tk.Label(info, text=f"Доступные для заказа размеры: {available_text}", bg=COLOR_MAIN,
             wraplength=520, justify="left").pack(anchor="w", pady=2)

    # Словарь «текст размера -> данные размера»: так по выбранному в списке тексту находим размер
    size_by_text = {format_size(item["size"]): item for item in available_sizes}

    choose_frame = tk.Frame(info, bg=COLOR_MAIN)
    choose_frame.pack(anchor="w", pady=15)
    tk.Label(choose_frame, text="Размер:", bg=COLOR_MAIN).pack(side="left")
    size_box = ttk.Combobox(choose_frame, values=list(size_by_text.keys()), state="readonly", width=8)
    size_box.pack(side="left", padx=(5, 15))

    tk.Label(choose_frame, text="Количество:", bg=COLOR_MAIN).pack(side="left")
    # validate="key" проверяет КАЖДОЕ нажатие клавиши: буквы и минус в поле просто не печатаются
    check_digits = window.register(is_digits_or_empty)
    quantity_entry = tk.Entry(choose_frame, width=6, validate="key", validatecommand=(check_digits, "%P"))
    quantity_entry.insert(0, "1")
    quantity_entry.pack(side="left", padx=(5, 15))

    def on_add_click():
        add_to_order(product, size_by_text.get(size_box.get()), quantity_entry.get())

    make_accent_button(choose_frame, "Добавить в заказ", on_add_click).pack(side="left")


def find_order_item(product_id, size_id):
    """Ищет в заказе позицию с такой же моделью и размером. Если нет - вернёт None."""
    for item in state["order"]:
        if item["product_id"] == product_id and item["size_id"] == size_id:
            return item
    return None


def add_to_order(product, size, quantity_text):
    """Проверяет выбор пользователя и добавляет позицию в заказ."""
    if size is None:
        messagebox.showwarning("Добавление в заказ", "Размер не выбран.\nВыберите размер из списка.")
        return
    if quantity_text == "" or int(quantity_text) < 1:
        messagebox.showwarning(
            "Добавление в заказ",
            "Количество должно быть целым числом больше нуля.\nВведите количество, например 1.")
        return
    quantity = int(quantity_text)

    # Если такая позиция уже есть в заказе, количество складывается, а не дублируется строкой.
    # Поэтому проверять лимит нужно по сумме «уже в заказе + добавляем сейчас».
    item = find_order_item(product["id"], size["size_id"])
    already_in_order = item["quantity"] if item is not None else 0
    if already_in_order + quantity > size["quantity"]:
        messagebox.showwarning(
            "Добавление в заказ",
            f"Размера {format_size(size['size'])} в наличии {size['quantity']} пар, "
            f"в заказе уже {already_in_order}.\nУменьшите количество.")
        return

    if item is not None:
        item["quantity"] += quantity
    else:
        state["order"].append({
            "product_id": product["id"],
            "name": product["name"],
            "manufacturer": product["manufacturer"],
            "size_id": size["size_id"],
            "size": size["size"],
            "available": size["quantity"],        # сколько всего можно заказать (для ограничения)
            "quantity": quantity,
            "price": product["final_price"],      # цена на момент оформления
        })
    messagebox.showinfo("Добавление в заказ", "Позиция добавлена в заказ.\nМожно выбрать ещё товары.")


# ---------------------------------------------------------------- экран 4: заказ

def show_order():
    clear_window("Заказ")
    window = state["window"]
    build_header("Ваш заказ", "К каталогу", show_catalog)
    items = state["order"]

    if not items:
        tk.Label(window, text="В заказе пока нет товаров.\nВыберите обувь в каталоге.",
                 bg=COLOR_MAIN).pack(pady=40)
        return

    rows_frame = tk.Frame(window, bg=COLOR_MAIN)
    rows_frame.pack(fill="x", pady=10)
    total_label = tk.Label(window, text="", bg=COLOR_MAIN, font=(FONT_NAME, 14, "bold"))

    def update_total():
        total = sum(item["quantity"] * item["price"] for item in items)
        total_label.config(text=f"Итого: {total:.2f} ₽")

    for item in items:
        build_order_row(rows_frame, item, update_total)
    update_total()
    total_label.pack(pady=10)

    buttons = tk.Frame(window, bg=COLOR_MAIN)
    buttons.pack(pady=10)
    make_accent_button(buttons, "Подтвердить заказ", confirm_order).pack(side="left", padx=10)
    tk.Button(buttons, text="Отказаться от заказа", command=cancel_order).pack(side="left", padx=10)


def build_order_row(parent, item, update_total):
    """Одна строка заказа: описание, количество (со стрелками) и кнопка «Удалить».
    Сделано отдельной функцией, чтобы у каждой строки были свои item и quantity_var."""
    row = tk.Frame(parent, bg=COLOR_MAIN, highlightbackground="black", highlightthickness=1)
    row.pack(fill="x", padx=10, pady=3)

    text = (f"{item['manufacturer']} | {item['name']}\n"
            f"Размер: {format_size(item['size'])}    Цена за пару: {item['price']:.2f} ₽")
    tk.Label(row, text=text, bg=COLOR_MAIN, justify="left").pack(side="left", padx=10, pady=5)

    def delete_item():
        state["order"].remove(item)
        show_order()   # перерисовываем экран заказа уже без этой позиции

    tk.Button(row, text="Удалить", command=delete_item).pack(side="right", padx=10)

    quantity_var = tk.IntVar(value=item["quantity"])

    def change_quantity():
        item["quantity"] = quantity_var.get()
        update_total()

    # state="readonly": менять число можно только стрелками, поэтому ввести ерунду невозможно;
    # верхняя граница to - сколько пар этого размера есть в наличии
    tk.Spinbox(row, from_=1, to=item["available"], textvariable=quantity_var, width=5,
               state="readonly", command=change_quantity).pack(side="right", padx=10)
    tk.Label(row, text="Количество:", bg=COLOR_MAIN).pack(side="right")


def confirm_order():
    if not messagebox.askyesno("Подтверждение заказа", "Оформить заказ?"):
        return
    try:
        order_id = save_order(state["user"]["id"], state["order"])
    except Exception as error:
        messagebox.showerror(
            "Заказ не оформлен",
            f"Не удалось сохранить заказ.\n{error}\n\nПроверьте состав заказа и повторите попытку.")
        return

    state["order"] = []   # заказ оформлен - собираем новый с нуля
    messagebox.showinfo("Заказ оформлен", f"Заказ №{order_id} оформлен. Спасибо!")
    show_catalog()        # каталог заново читает БД, поэтому остатки уже уменьшены


def cancel_order():
    if messagebox.askyesno("Отказ от заказа", "Отказаться от заказа?\nВсе добавленные позиции будут удалены."):
        state["order"] = []
        show_catalog()