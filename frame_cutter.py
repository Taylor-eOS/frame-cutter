import os
import tkinter as tk
from PIL import Image
from utils import BACKGROUND, add_button, add_status, choose_images, create_window, fit_scale, load_image, make_photo, output_path, save_image, show_photo

FRAME_SIZE = 768
FOLDER = os.path.dirname(os.path.abspath(__file__))
PAD_TO_FRAME = False
NUDGE_STEP = 2
NUDGE_FAST = 5
FRAME_COLOR = "#ff2020"
files = []
index = 0
image = None
photo = None
scale = 1.0
pad = 0.0
fx = 0
fy = 0
take = 0
root = None
canvas = None
status = None
offset_text = None
offset_label = None

def ask_frame_size():
    global FRAME_SIZE
    while True:
        answer = input(f"Frame size in pixels ({FRAME_SIZE}): ").strip()
        if not answer:
            return
        if answer.isdecimal() and int(answer) > 0:
            FRAME_SIZE = int(answer)
            return
        print("Please enter a positive whole number or press Enter for the default")

def compute_scale():
    return fit_scale(root, image.width + FRAME_SIZE, image.height + FRAME_SIZE)

def clamp_frame():
    global fx, fy
    half = FRAME_SIZE // 2
    fx = max(-half, min(fx, image.width - half))
    fy = max(-half, min(fy, image.height - half))

def draw_frame():
    x1 = pad + fx * scale
    y1 = pad + fy * scale
    canvas.coords("frame", x1, y1, x1 + FRAME_SIZE * scale, y1 + FRAME_SIZE * scale)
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
    global image, photo, scale, pad, take
    path = files[index]
    image = load_image(path)
    take = 0
    scale = compute_scale()
    pad = FRAME_SIZE / 2 * scale
    photo = make_photo(image, scale)
    show_photo(canvas, photo, round((image.width + FRAME_SIZE) * scale), round((image.height + FRAME_SIZE) * scale), pad)
    canvas.create_rectangle(0, 0, 0, 0, outline=FRAME_COLOR, width=2, tags="frame")
    set_frame((image.width - FRAME_SIZE) // 2, (image.height - FRAME_SIZE) // 2)
    status.set(f"{index + 1}/{len(files)}  {os.path.basename(path)}  {image.width}x{image.height}")

def advance():
    global index
    index += 1
    if index >= len(files):
        root.destroy()
        return
    show_image()

def cut_frame():
    if PAD_TO_FRAME:
        frame = Image.new("RGB", (FRAME_SIZE, FRAME_SIZE), BACKGROUND)
        frame.paste(image, (-fx, -fy))
        return frame
    return image.crop((max(fx, 0), max(fy, 0), min(fx + FRAME_SIZE, image.width), min(fy + FRAME_SIZE, image.height)))

def save_take():
    global take
    path = output_path(files[index], take + 1)
    save_image(cut_frame(), path)
    take += 1
    status.set(f"Saved {os.path.basename(path)}")

def save_frame():
    save_take()
    advance()

def save_again():
    save_take()

def build_window():
    global root, canvas, status, offset_text, offset_label
    root, canvas, bar = create_window()
    root.title("Frame cutter")
    offset_text = tk.StringVar()
    add_button(bar, "Next image", save_frame)
    add_button(bar, "Same again", save_again)
    add_button(bar, "Skip", advance)
    offset_label = tk.Label(bar, textvariable=offset_text, width=12, anchor="w")
    offset_label.pack(side="left", padx=(10, 0))
    status = add_status(bar)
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
    files = choose_images(FOLDER)[1]
    ask_frame_size()
    build_window()
    show_image()
    root.mainloop()

if __name__ == "__main__":
    main()
