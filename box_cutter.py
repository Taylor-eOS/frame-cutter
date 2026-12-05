import os
import math
import tkinter as tk
from utils import add_button, create_window, fit_scale, list_images, load_image, make_photo, output_path, save_image

MULTIPLE = 32
#FOLDER = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.expanduser("~/Desktop")
DRAWN_COLOR = "#ffd000"
BOX_COLOR = "#ff2020"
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
square = None
drawn_id = None
final_id = None

def ask_folder():
    global FOLDER
    answer = input(f"Folder with images ({FOLDER}): ").strip().strip("'\"")
    if answer:
        FOLDER = os.path.abspath(os.path.expanduser(answer))
    if not os.path.isdir(FOLDER):
        print(f"Not a folder: {FOLDER}")
        return False
    return True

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
    out_w = math.ceil((x2 - x1) / MULTIPLE) * MULTIPLE
    out_h = math.ceil((y2 - y1) / MULTIPLE) * MULTIPLE
    if square.get():
        out_w = out_h = max(out_w, out_h)
        limit_w = limit_h = min(limit_w, limit_h)
    out_w = min(out_w, limit_w)
    out_h = min(out_h, limit_h)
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
    #status.set(f"Selection {x2 - x1}x{y2 - y1}   Cut {right - left}x{bottom - top}")
    status.set(f"Cut {right - left}x{bottom - top}")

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

def toggle_square():
    square.set(not square.get())
    draw_box()

def cut_image(path):
    fitted = fit_box(reference.width, reference.height)
    if fitted is None:
        return None
    stem, extension = os.path.splitext(path)
    sized_path = f"{stem} {fitted[2] - fitted[0]}{extension}"
    save_image(reference.crop(fitted), output_path(sized_path))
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
    global root, canvas, status, square
    root, canvas, bar = create_window()
    status = tk.StringVar()
    square = tk.BooleanVar(value=False)
    add_button(bar, "Cut image", confirm)
    add_button(bar, "Skip", skip)
    tk.Checkbutton(bar, text="Square", variable=square, command=draw_box, takefocus=False).pack(side="left", padx=(10, 0))
    tk.Label(bar, textvariable=status).pack(side="left", padx=10)
    canvas.bind("<Button-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    root.bind("<Return>", lambda event: confirm())
    root.bind("<Escape>", lambda event: clear_box())
    root.bind("<s>", lambda event: toggle_square())

def show_reference():
    global photo, scale, drawn_id, final_id, box
    box = None
    root.title(f"Box cutter  {index + 1}/{len(files)}  {os.path.basename(files[index])}")
    scale = fit_scale(root, reference.width, reference.height)
    photo = make_photo(reference, scale)
    canvas.delete("all")
    canvas.config(width=photo.width(), height=photo.height())
    canvas.create_image(0, 0, image=photo, anchor="nw")
    drawn_id = canvas.create_rectangle(0, 0, 0, 0, outline=DRAWN_COLOR, dash=(4, 4))
    final_id = canvas.create_rectangle(0, 0, 0, 0, outline=BOX_COLOR, width=2)
    draw_box()

def main():
    global files
    if not ask_folder():
        return
    files = list_images(FOLDER)
    if not files:
        print(f"No images found in {FOLDER}")
        return
    if not load_reference():
        print("No image could be opened")
        return
    build_window()
    show_reference()
    root.mainloop()
    print(f"Saved {saved} of {len(files)} images to {FOLDER}")

if __name__ == "__main__":
    main()
