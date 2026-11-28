import os
import math
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

MULTIPLE = 32
FOLDER = os.path.dirname(os.path.abspath(__file__))
OUTPUT_NAME = "output"
SUFFIX = "_c"
EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
BACKGROUND = (255, 255, 255)
SCREEN_FRACTION_W = 0.9
SCREEN_FRACTION_H = 0.8
JPEG_QUALITY = 95
DRAWN_COLOR = "#ffd000"
BOX_COLOR = "#ff2020"
CANVAS_COLOR = "#505050"
files = []
index = 0
saved = 0
reference = None
photo = None
scale = 1.0
start = None
box = None
root = None
canvas = None
status = None
drawn_id = None
final_id = None

def ask_folder():
    global FOLDER
    try:
        answer = input(f"Folder with images ({FOLDER}): ").strip().strip("'\"")
    except EOFError:
        return True
    if not answer:
        return True
    answer = os.path.abspath(os.path.expanduser(answer))
    if not os.path.isdir(answer):
        print(f"Not a folder: {answer}")
        return False
    FOLDER = answer
    return True

def is_readable(path):
    try:
        with Image.open(path):
            return True
    except OSError:
        return False

def list_images():
    result = []
    for name in sorted(os.listdir(FOLDER)):
        ext = os.path.splitext(name)[1]
        path = os.path.join(FOLDER, name)
        if ext.lower() in EXTENSIONS and os.path.isfile(path) and is_readable(path):
            result.append(path)
    return result

def load_image(path):
    with Image.open(path) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGBA")
    flat = Image.new("RGB", source.size, BACKGROUND)
    flat.paste(source, mask=source.getchannel("A"))
    return flat

def load_reference():
    global reference, index
    while index < len(files):
        try:
            reference = load_image(files[index])
        except OSError:
            print(f"Cannot open {files[index]}")
            index += 1
            continue
        return True
    return False

def fit_box(width, height):
    x1, y1, x2, y2 = box
    limit_w = width // MULTIPLE * MULTIPLE
    limit_h = height // MULTIPLE * MULTIPLE
    if limit_w == 0 or limit_h == 0:
        return None
    out_w = min(math.ceil((x2 - x1) / MULTIPLE) * MULTIPLE, limit_w)
    out_h = min(math.ceil((y2 - y1) / MULTIPLE) * MULTIPLE, limit_h)
    left = max(0, min(round((x1 + x2) / 2 - out_w / 2), width - out_w))
    top = max(0, min(round((y1 + y2) / 2 - out_h / 2), height - out_h))
    return left, top, left + out_w, top + out_h

def draw_box():
    if box is None:
        canvas.coords(drawn_id, 0, 0, 0, 0)
        canvas.coords(final_id, 0, 0, 0, 0)
        status.set("Draw a box on the image")
        return
    x1, y1, x2, y2 = box
    canvas.coords(drawn_id, x1 * scale, y1 * scale, x2 * scale, y2 * scale)
    fitted = fit_box(reference.width, reference.height)
    if fitted is None:
        canvas.coords(final_id, 0, 0, 0, 0)
        status.set(f"Image is smaller than {MULTIPLE}px")
        return
    left, top, right, bottom = fitted
    canvas.coords(final_id, left * scale, top * scale, right * scale, bottom * scale)
    status.set(f"Selection {x2 - x1}x{y2 - y1}   Cut {right - left}x{bottom - top}")

def set_box(a, b):
    global box
    x1, x2 = sorted((a[0], b[0]))
    y1, y2 = sorted((a[1], b[1]))
    box = (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None
    draw_box()

def to_image(event):
    x = max(0, min(round(event.x / scale), reference.width))
    y = max(0, min(round(event.y / scale), reference.height))
    return x, y

def on_press(event):
    global start
    start = to_image(event)
    set_box(start, start)

def on_drag(event):
    set_box(start, to_image(event))

def clear_box():
    global box
    box = None
    draw_box()

def output_path(path):
    stem, ext = os.path.splitext(os.path.basename(path))
    return os.path.join(FOLDER, OUTPUT_NAME, f"{stem}{SUFFIX}{ext}")

def cut_image(path):
    fitted = fit_box(reference.width, reference.height)
    if fitted is None:
        return None
    target = output_path(path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    options = {"quality": JPEG_QUALITY} if target.lower().endswith((".jpg", ".jpeg")) else {}
    reference.crop(fitted).save(target, **options)
    return fitted

def advance():
    global index
    index += 1
    if load_reference():
        show_reference()
    else:
        root.destroy()

def confirm():
    global saved
    if box is None:
        status.set("Draw a box first")
        return
    path = files[index]
    try:
        fitted = cut_image(path)
    except (OSError, ValueError, SystemError) as error:
        status.set(f"Failed: {error}")
        return
    if fitted is None:
        status.set(f"Image is smaller than {MULTIPLE}px")
        return
    saved += 1
    print(f"{index + 1}/{len(files)}  {os.path.basename(path)}  {fitted[2] - fitted[0]}x{fitted[3] - fitted[1]}")
    advance()

def skip():
    print(f"{index + 1}/{len(files)}  {os.path.basename(files[index])}  skipped")
    advance()

def build_window():
    global root, canvas, status
    root = tk.Tk()
    status = tk.StringVar()
    canvas = tk.Canvas(root, bg=CANVAS_COLOR, highlightthickness=0, cursor="crosshair")
    canvas.pack()
    bar = tk.Frame(root)
    bar.pack(fill="x", padx=8, pady=6)
    tk.Button(bar, text="Cut image", command=confirm, takefocus=False).pack(side="left")
    tk.Button(bar, text="Skip", command=skip, takefocus=False).pack(side="left", padx=(6, 0))
    tk.Button(bar, text="Clear", command=clear_box, takefocus=False).pack(side="left", padx=(6, 0))
    tk.Label(bar, textvariable=status).pack(side="left", padx=10)
    canvas.bind("<Button-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    root.bind("<Return>", lambda event: confirm())
    root.bind("<Escape>", lambda event: clear_box())

def show_reference():
    global photo, scale, drawn_id, final_id, box
    box = None
    root.title(f"Box cutter  {index + 1}/{len(files)}  {os.path.basename(files[index])}")
    max_w = root.winfo_screenwidth() * SCREEN_FRACTION_W
    max_h = root.winfo_screenheight() * SCREEN_FRACTION_H
    scale = min(max_w / reference.width, max_h / reference.height, 1.0)
    shown = reference.resize((max(1, round(reference.width * scale)), max(1, round(reference.height * scale))), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(shown)
    canvas.delete("all")
    canvas.config(width=shown.width, height=shown.height)
    canvas.create_image(0, 0, image=photo, anchor="nw")
    drawn_id = canvas.create_rectangle(0, 0, 0, 0, outline=DRAWN_COLOR, dash=(4, 4))
    final_id = canvas.create_rectangle(0, 0, 0, 0, outline=BOX_COLOR, width=2)
    draw_box()

def main():
    global files
    if not ask_folder():
        return
    files = list_images()
    if not files:
        print(f"No images found in {FOLDER}")
        return
    if not load_reference():
        print("No image could be opened")
        return
    build_window()
    show_reference()
    root.mainloop()
    print(f"Saved {saved} of {len(files)} images to {os.path.join(FOLDER, OUTPUT_NAME)}")

if __name__ == "__main__":
    main()
