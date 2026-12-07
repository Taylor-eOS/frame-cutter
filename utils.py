import os
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
SUFFIX = "_cut"
BACKGROUND = (255, 255, 255)
SCREEN_FRACTION_W = 0.9
SCREEN_FRACTION_H = 0.8
JPEG_QUALITY = 95
CANVAS_COLOR = "#505050"
SAVE_ERRORS = (OSError, ValueError, SystemError)

def list_images(folder):
    paths = [os.path.join(folder, name) for name in sorted(os.listdir(folder)) if name.lower().endswith(EXTENSIONS)]
    return [path for path in paths if os.path.isfile(path)]

def choose_images(default):
    answer = input(f"Folder with images ({default}): ").strip().strip("'\"")
    folder = os.path.abspath(os.path.expanduser(answer)) if answer else default
    if not os.path.isdir(folder):
        print(f"Not a folder: {folder}")
        return None
    paths = list_images(folder)
    if not paths:
        print(f"No images found in {folder}")
        return None
    return folder, paths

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
