import os
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
SUFFIX = "_cut"
BACKGROUND = (255, 255, 255)
SCREEN_FRACTION_W = 0.9
SCREEN_FRACTION_H = 0.8
JPEG_QUALITY = 100
CANVAS_COLOR = "#505050"

def list_images(folder):
    return [os.path.join(folder, name) for name in sorted(os.listdir(folder)) if name.lower().endswith(EXTENSIONS)]

def choose_images(default):
    answer = input(f"Folder with images ({default}): ").strip().strip("'\"")
    folder = os.path.abspath(os.path.expanduser(answer)) if answer else default
    return folder, list_images(folder)

def output_path(path, tag=""):
    stem, ext = os.path.splitext(path)
    return f"{stem}{SUFFIX}{tag}{ext}"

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
    size = (round(image.width * scale), round(image.height * scale))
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

def add_status(bar):
    status = tk.StringVar()
    tk.Label(bar, textvariable=status).pack(side="left", padx=10)
    return status

def show_photo(canvas, photo, width, height, pad=0):
    canvas.config(width=width, height=height)
    canvas.delete("all")
    canvas.create_image(pad, pad, image=photo, anchor="nw")
