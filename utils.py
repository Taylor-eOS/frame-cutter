import os
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
BACKGROUND = (255, 255, 255)
SCREEN_FRACTION_W = 0.9
SCREEN_FRACTION_H = 0.8
JPEG_QUALITY = 95
CANVAS_COLOR = "#505050"

def is_readable(path):
    try:
        with Image.open(path):
            return True
    except OSError:
        return False

def list_images(folder, exclude=None):
    result = []
    for name in sorted(os.listdir(folder)):
        stem, ext = os.path.splitext(name)
        path = os.path.join(folder, name)
        if ext.lower() in EXTENSIONS and not (exclude and exclude(stem)) and os.path.isfile(path) and is_readable(path):
            result.append(path)
    return result

def load_image(path):
    with Image.open(path) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGBA")
    flat = Image.new("RGB", source.size, BACKGROUND)
    flat.paste(source, mask=source.getchannel("A"))
    return flat

def save_image(image, path):
    options = {"quality": JPEG_QUALITY} if path.lower().endswith((".jpg", ".jpeg")) else {}
    image.save(path, **options)

def fit_scale(root, width, height):
    max_w = root.winfo_screenwidth() * SCREEN_FRACTION_W
    max_h = root.winfo_screenheight() * SCREEN_FRACTION_H
    return min(max_w / width, max_h / height, 1.0)

def make_photo(image, scale):
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return ImageTk.PhotoImage(image.resize(size, Image.Resampling.LANCZOS))

def create_window():
    root = tk.Tk()
    canvas = tk.Canvas(root, bg=CANVAS_COLOR, highlightthickness=0, cursor="crosshair")
    canvas.pack()
    bar = tk.Frame(root)
    bar.pack(fill="x", padx=8, pady=6)
    return root, canvas, bar

def add_button(bar, text, command):
    padx = (6, 0) if bar.winfo_children() else 0
    tk.Button(bar, text=text, command=command, takefocus=False).pack(side="left", padx=padx)
