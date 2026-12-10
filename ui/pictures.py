import os

from PIL import Image, ImageTk

from config import IMAGES_DIR, PLACEHOLDER_PATH


def choose_image_path(image_name):
    path = PLACEHOLDER_PATH
    if image_name:
        image_file_path = os.path.join(IMAGES_DIR, os.path.basename(str(image_name)))
        if os.path.exists(image_file_path):
            path = image_file_path
    return path


def load_picture(image_name, size=(110, 90)):
    path = choose_image_path(image_name)
    try:
        image = Image.open(path).resize(size)
    except Exception:
        image = Image.open(PLACEHOLDER_PATH).resize(size)
    return ImageTk.PhotoImage(image)