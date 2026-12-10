'''Ступень C: tkinter (train_c.py, один маленький экран на задание)'''
import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from config import FONT_NAME, LOGO_PATH

'''1. Окно с заголовком, надписью и кнопкой «Нажми». При каждом нажатии надпись показывает число нажатий. 
(Подумайте, где хранить число.)'''
window = tk.Tk()
window.geometry("400x250")
window.title("Задание 1")

clicks = 0  # подсмотрела

def click():
    global clicks # подсмотрела
    clicks += 1
    label.config(text=f"Количество кликов:\n{clicks}")


label = tk.Label(window, text=f"Количество кликов:\n0", font=(FONT_NAME, 16, "bold"))
label.pack(pady=5)
tk.Button(window, text="Нажми", command=click).pack(pady=5)

window.mainloop()

'''2. Поле ввода и кнопка. Нажатие записывает введённый текст большими буквами в надпись. 
Если поле пустое, показывается предупреждение.'''
window = tk.Tk()
window.geometry("400x250")
window.title("Задание 2")

def upper_text():
    text = entry.get() # подсмотрела
    if text:
        text_entry_label.config(text=text.upper()) # подсмотрела
    else:
        messagebox.showwarning("Запись", "Поле пустое")


text_entry_label = tk.Label(window, text="Ваш текст", font=(FONT_NAME, 16, "bold"))
text_entry_label.pack(pady=5)
entry = tk.Entry(window, width=20, font=(FONT_NAME, 14))
entry.pack(pady=5)
text_button = tk.Button(window, text="Записать", command=upper_text)
text_button.pack(pady=5)

window.mainloop()

'''3. Поле, в которое можно ввести только цифры (буквы и минус не печатаются).'''
window = tk.Tk()
window.geometry("400x250")
window.title("Задание 3")

def only_digits(new_value):
    return new_value.isdigit() or new_value == "" # подсмотрела


only_numbers_entry = tk.Entry(window, width=20, font=(FONT_NAME, 16, "bold"), validate="key",
                              validatecommand=(window.register(only_digits), "%P")) # подсмотрела
only_numbers_entry.pack(pady=5)

window.mainloop()

'''4. Пять рамок-карточек со своими цветами: чётные белые, нечётные #D2F6E7. 
Внутри каждой текст, причём фон текста совпадает с фоном карточки.'''
window = tk.Tk()
window.geometry("400x250")
window.title("Задание 4")

for i in range(5): # подсмотрела
    if i % 2 == 0:
        bg_color = "white"
    else:
        bg_color = "#D2F6E7"

    card = tk.Frame(window, bg=bg_color, width=300, height=60)
    card.pack(pady=5)

    text = tk.Label(card, text=f"Карточка {i}", bg=bg_color, font=(FONT_NAME, 14))
    text.pack(expand=True)

window.mainloop()

'''5. Выпадающий список из трёх категорий. Выбранная категория сразу, без кнопки, показывается в надписи.'''
categories = ["Детская обувь", "Женская обувь", "Мужская обувь"]

window = tk.Tk()
window.geometry("400x250")
window.title("Задание 5")

def on_select(event):
    label.config(text="Выбрано: " + combo.get())

combo = ttk.Combobox(window, values=categories)
combo.pack(pady=10)
combo.bind("<<ComboboxSelected>>", on_select)

label = tk.Label(window, text="Выбрано: " + combo.get(), font=(FONT_NAME, 14, "bold"))
label.pack()

window.mainloop()

'''6. Поиск в реальном времени: десять слов на экране, при каждой нажатой клавише остаются только слова, 
содержащие введённый текст (без учёта регистра).'''
window = tk.Tk()
window.geometry("400x400")
window.title("Задание 6")

words = ["Азбука", "Звезда", "Осьминог", "Парта", "Стол", "Карта", "Чашка", "Лес", "Кит", "Камера"]

def check_search(event):
    text = entry.get().lower()
    filtered_words = [w for w in words if text in w.lower()]
    label_list.config(text="\n".join(filtered_words))

entry = tk.Entry(window, font=(FONT_NAME, 14))
entry.pack(pady=10, padx=10)
entry.bind("<KeyRelease>", check_search)

label_list = tk.Label(window, text="\n".join(words), font=(FONT_NAME, 14), justify="left")
label_list.pack(pady=10)

window.mainloop()

'''7. Прокручиваемая область с сорока надписями (колесо мыши тоже работает).'''
window = tk.Tk()
window.geometry("400x400")
window.title("Задание 7")

cities = ["Москва", "Санкт-Петербург", "Волгоград", "Новосибирск", "Рязань", "Ростов-на-Дону", "Сочи", "Екатеринбург",
             "Нижний Новгород", "Казань", "Самара", "Челябинск", "Омск", "Уфа", "Красноярск", "Пермь", "Воронеж"]

frame_list = tk.Frame(window)
frame_list.pack(pady=5)
scroll = tk.Scrollbar(frame_list)
listbox = tk.Listbox(frame_list, width=40, height=8, yscrollcommand=scroll.set)
scroll.pack(side="right", fill="y")
listbox.pack(side="left")
for city in cities:
    listbox.insert(tk.END, city)

window.mainloop()

'''8. Две «страницы» в одном окне. Кнопка «Далее» открывает вторую, 
кнопка «Назад» возвращает на первую, и у каждой свой заголовок окна.'''
window = tk.Tk()
window.geometry("400x400")
window.title("Задание 8")

def next_page():
    notebook.select(1)

def previous_page():
    notebook.select(0)

notebook = ttk.Notebook(window)
notebook.pack(fill="both", expand=True, padx=5, pady=5)

tab1 = ttk.Frame(notebook)
tab2 = ttk.Frame(notebook)

notebook.add(tab1, text="Окно 1")
notebook.add(tab2, text="Окно 2")

tk.Button(tab1, text="Далее", command=next_page).pack()
tk.Button(tab2, text="Назад", command=previous_page).pack()

window.mainloop()

'''9. Картинка из resources с запасным вариантом: настоящий файл, 
несуществующий и повреждённый (текстовый файл с расширением .png).'''
window = tk.Tk()
window.geometry("400x400")
window.title("Задание 9")

PLACE_PATH = None
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
CORRUPTED_PATH = os.path.join(RESOURCES_DIR, "text.png")

files_to_try = [LOGO_PATH, PLACE_PATH, CORRUPTED_PATH]

photo = None

for path in files_to_try:
    try:
        photo = tk.PhotoImage(file=path)
        print(f"Успешно загружено: {path}")
        break
    except tk.TclError:
        print(f"Ошибка загрузки: {path} (файл поврежден или отсутствует)")

if photo:
    label = tk.Label(window, image=photo)
    label.pack(pady=20, padx=20)
else:
    label = tk.Label(window, text="Ошибка: Картинки недоступны", fg="red", font=(FONT_NAME, 14))
    label.pack(pady=20, padx=20)

window.mainloop()

'''10. Карточка товара по макету из КИМ с тестовым словарём: картинка слева, 
три строки текста, цена справа, красный фон, если пар не больше трёх.'''
window = tk.Tk()
window.geometry("400x400")
window.title("Задание 10")

PRODUCTS = [
    {"title": "Производство 1 | Название А", "category": "Категория Х", "count": "10 шт.", "composition": "Состав 1", "price": "1 500 ₽"},
    {"title": "Производство 2 | Название Б", "category": "Категория Y", "count": "2 шт.", "composition": "Состав 2", "price": "2 300 ₽"},
    {"title": "Производство 3 | Название В", "category": "Категория Z", "count": "55 шт.", "composition": "Состав 3", "price": "990 ₽"}
]

def load_product_image(size=(110, 90)):
    files_to_try = [LOGO_PATH, PLACE_PATH, CORRUPTED_PATH]
    for path in files_to_try:
        try:
            img = Image.open(path)
            img = img.resize((110,90))
            return ImageTk.PhotoImage(img)
        except Exception:
            continue
    return None

product_photo = load_product_image()

card_bg = "#FFCCCC" if len(PRODUCTS) <= 3 else "#F0F0F0"

for prod in PRODUCTS:
    card = tk.Frame(window, bg=card_bg, bd=1, relief="solid")
    card.pack(fill=tk.X, padx=15, pady=5)

    card.columnconfigure(1, weight=1)

    if product_photo:
        img_label = tk.Label(card, image=product_photo, bg=card_bg)
    else:
        img_label = tk.Label(card, text="[ Иконка ]", font=("Arial", 10), bg=card_bg, width=12, height=4,
                             relief="groove")
    img_label.grid(row=0, column=0, rowspan=4, padx=10, pady=10, sticky="w")

    title_lbl = tk.Label(card, text=prod["title"], font=("Arial", 11, "bold"), bg=card_bg, anchor="w")
    title_lbl.grid(row=0, column=1, columnspan=2, sticky="ew", padx=5, pady=(5, 2))

    cat_lbl = tk.Label(card, text=f"Категория: {prod['category']}", font=("Arial", 9), bg=card_bg, anchor="w")
    cat_lbl.grid(row=1, column=1, sticky="ew", padx=5)

    count_lbl = tk.Label(card, text=f"Количество: {prod['count']} пар", font=("Arial", 9), bg=card_bg, anchor="w")
    count_lbl.grid(row=2, column=1, sticky="ew", padx=5)

    comp_lbl = tk.Label(card, text=f"Состав: {prod['composition']}", font=("Arial", 9), bg=card_bg, anchor="w")
    comp_lbl.grid(row=3, column=1, sticky="ew", padx=5, pady=(0, 5))

    price_lbl = tk.Label(card, text=prod["price"], font=("Arial", 14, "bold"), bg=card_bg, anchor="e")
    price_lbl.grid(row=0, column=2, rowspan=4, padx=15, sticky="e")

window.mainloop()