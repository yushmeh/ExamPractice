import os


APP_NAME = "Чудо Обвуь"


DB_SETTINGS = {
    "host": "localhost",
    "port": 5432,
    "dbname": "exam_shoeshop",
    "user": "postgres",
    "password": "1234",
}


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
IMAGES_DIR = os.path.join(RESOURCES_DIR, "images")
PLACEHOLDER_PATH = os.path.join(RESOURCES_DIR, "picture.png")
LOGO_PATH = os.path.join(RESOURCES_DIR, "Чудо Обувь.png")
ICON_PATH = os.path.join(RESOURCES_DIR, "Чудо Обувь.ico")
CORRUPTED_PATH = os.path.join(RESOURCES_DIR, "text.png")


COLOR_MAIN = "#FFFFFF"
COLOR_ADDITIONAL = "#D2F6E7"
COLOR_ACCENT = "#70B2AF"
COLOR_LOW_STOCK = "#FF8080"
FONT_NAME = "Calibri"


DISCOUNT_PERCENT = 25
LOW_STOCK_LIMIT = 3


ALL_CATEGORIES = "Все категории"
SORT_NONE = "Без сортировки"
SORT_ASC = "Цена: по возрастанию"
SORT_DESC = "Цена: по убыванию"