import os
import tkinter as tk
from PIL import Image, ImageOps, ImageTk

FRAME_SIZE = 768
FOLDER = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FOLDER = os.path.join(FOLDER, "output")
SUFFIX = "_c"
EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
BACKGROUND = (255, 255, 255)
PAD_TO_FRAME = False
SCREEN_FRACTION_W = 0.9
SCREEN_FRACTION_H = 0.8
NUDGE_STEP = 2
NUDGE_FAST = 5
JPEG_QUALITY = 95
FRAME_COLOR = "#ff2020"
CANVAS_COLOR = "#505050"
files = []
index = 0
current_path = None
image = None
photo = None
scale = 1.0
pad = 0.0
fx = 0
fy = 0
take = 0
frame_id = None
root = None
canvas = None
status = None
offset_text = None
offset_label = None

def ask_frame_size():
    global FRAME_SIZE
    try:
        answer = input(f"Frame size in pixels ({FRAME_SIZE}): ").strip()
    except EOFError:
        return
    if not answer:
        return
    if answer.isdecimal() and int(answer) > 0:
        FRAME_SIZE = int(answer)
    else:
        print(f"Invalid value, using {FRAME_SIZE}")

def is_output(stem):
    head, sep, tail = stem.rpartition(SUFFIX)
    return bool(sep) and (tail == "" or tail.isdigit())

def is_readable(path):
    try:
        with Image.open(path):
            return True
    except OSError:
        return False

def list_images():
    result = []
    for name in sorted(os.listdir(FOLDER)):
        stem, ext = os.path.splitext(name)
        path = os.path.join(FOLDER, name)
        if ext.lower() in EXTENSIONS and not is_output(stem) and is_readable(path):
            result.append(path)
    return result

def load_image(path):
    with Image.open(path) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGBA")
    flat = Image.new("RGB", source.size, BACKGROUND)
    flat.paste(source, mask=source.getchannel("A"))
    return flat

def compute_scale():
    max_w = root.winfo_screenwidth() * SCREEN_FRACTION_W
    max_h = root.winfo_screenheight() * SCREEN_FRACTION_H
    return min(max_w / (image.width + FRAME_SIZE), max_h / (image.height + FRAME_SIZE), 1.0)

def clamp_frame():
    global fx, fy
    half = FRAME_SIZE // 2
    fx = max(-half, min(fx, image.width - half))
    fy = max(-half, min(fy, image.height - half))

def draw_frame():
    x1 = pad + fx * scale
    y1 = pad + fy * scale
    canvas.coords(frame_id, x1, y1, x1 + FRAME_SIZE * scale, y1 + FRAME_SIZE * scale)
    offset_text.set(f"Y offset: {fy}")
    offset_label.config(fg="#008000" if fy == 0 else "#c00000")

def set_frame(x, y):
    global fx, fy
    fx, fy = x, y
    clamp_frame()
    draw_frame()

def on_pointer(event):
    set_frame(round((event.x - pad) / scale - FRAME_SIZE / 2), round((event.y - pad) / scale - FRAME_SIZE / 2))

def nudge(dx, dy):
    set_frame(fx + dx, fy + dy)

def show_image():
    global image, photo, scale, pad, frame_id, current_path, take
    path = files[index]
    try:
        loaded = load_image(path)
    except OSError:
        print(f"Cannot open {path}")
        advance()
        return
    image = loaded
    current_path = path
    take = 0
    scale = compute_scale()
    pad = FRAME_SIZE / 2 * scale
    shown = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(shown)
    canvas.config(width=round((image.width + FRAME_SIZE) * scale), height=round((image.height + FRAME_SIZE) * scale))
    canvas.delete("all")
    canvas.create_image(pad, pad, image=photo, anchor="nw")
    frame_id = canvas.create_rectangle(0, 0, 0, 0, outline=FRAME_COLOR, width=2)
    set_frame((image.width - FRAME_SIZE) // 2, (image.height - FRAME_SIZE) // 2)
    status.set(f"{index + 1}/{len(files)}  {os.path.basename(path)}  {image.width}x{image.height}")

def advance():
    global index
    index += 1
    if index >= len(files):
        root.destroy()
        return
    show_image()

def output_path(tag):
    stem, ext = os.path.splitext(os.path.basename(current_path))
    return os.path.join(OUTPUT_FOLDER, f"{stem}{SUFFIX}{tag}{ext}")

def cut_frame():
    if PAD_TO_FRAME:
        frame = Image.new("RGB", (FRAME_SIZE, FRAME_SIZE), BACKGROUND)
        frame.paste(image, (-fx, -fy))
        return frame
    return image.crop((max(fx, 0), max(fy, 0), min(fx + FRAME_SIZE, image.width), min(fy + FRAME_SIZE, image.height)))

def write_frame(path):
    options = {"quality": JPEG_QUALITY} if path.lower().endswith((".jpg", ".jpeg")) else {}
    try:
        cut_frame().save(path, **options)
    except (OSError, ValueError, SystemError) as error:
        status.set(f"Save failed: {error}")
        return False
    return True

def save_take():
    global take
    path = output_path(take + 1)
    if not write_frame(path):
        return False
    take += 1
    status.set(f"Saved {os.path.basename(path)}")
    return True

def save_frame():
    if save_take():
        advance()

def save_again():
    save_take()

def build_window():
    global root, canvas, status, offset_text, offset_label
    root = tk.Tk()
    root.title("Frame cutter")
    status = tk.StringVar()
    offset_text = tk.StringVar()
    canvas = tk.Canvas(root, bg=CANVAS_COLOR, highlightthickness=0, cursor="crosshair")
    canvas.pack()
    bar = tk.Frame(root)
    bar.pack(fill="x", padx=8, pady=6)
    tk.Button(bar, text="Next image", command=save_frame, takefocus=False).pack(side="left")
    tk.Button(bar, text="Same again", command=save_again, takefocus=False).pack(side="left", padx=(6, 0))
    tk.Button(bar, text="Skip", command=advance, takefocus=False).pack(side="left", padx=(6, 0))
    offset_label = tk.Label(bar, textvariable=offset_text, width=12, anchor="w")
    offset_label.pack(side="left", padx=(10, 0))
    tk.Label(bar, textvariable=status).pack(side="left", padx=10)
    canvas.bind("<Button-1>", on_pointer)
    canvas.bind("<B1-Motion>", on_pointer)
    root.bind("<Return>", lambda event: save_frame())
    root.bind("<space>", lambda event: save_again())
    root.bind("<n>", lambda event: advance())
    for key, dx, dy in (("Left", -1, 0), ("Right", 1, 0), ("Up", 0, -1), ("Down", 0, 1)):
        root.bind(f"<{key}>", lambda event, dx=dx, dy=dy: nudge(dx * NUDGE_STEP, dy * NUDGE_STEP))
        root.bind(f"<Shift-{key}>", lambda event, dx=dx, dy=dy: nudge(dx * NUDGE_FAST, dy * NUDGE_FAST))

def main():
    global files
    files = list_images()
    if not files:
        print(f"No images found in {FOLDER}")
        return
    ask_frame_size()
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    build_window()
    root.after(0, show_image)
    root.mainloop()

if __name__ == "__main__":
    main()
