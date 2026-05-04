import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


class HSLApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 7 HSL — Variant 18")

        self.original_image = None
        self.preview_image = None
        self.current_image = None
        self.photo = None

        self.hsl_pixels = []
        self.after_id = None

        self.h_shift = tk.IntVar(value=0)
        self.s_value = tk.IntVar(value=100)
        self.l_value = tk.IntVar(value=100)
        self.invert_progress = tk.IntVar(value=0)

        self.create_widgets()

    def create_widgets(self):
        self.image_label = tk.Label(self.root, text="Load image")
        self.image_label.pack(padx=10, pady=10)

        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10)

        tk.Button(frame, text="Open image", command=self.open_image).pack(fill="x", pady=3)

        tk.Label(frame, text="Hue shift").pack()
        tk.Scale(frame, from_=0, to=360, orient="horizontal",
                 variable=self.h_shift, command=self.schedule_update).pack(fill="x")

        tk.Label(frame, text="Saturation (%)").pack()
        tk.Scale(frame, from_=0, to=200, orient="horizontal",
                 variable=self.s_value, command=self.schedule_update).pack(fill="x")

        tk.Label(frame, text="Lightness (%)").pack()
        tk.Scale(frame, from_=0, to=200, orient="horizontal",
                 variable=self.l_value, command=self.schedule_update).pack(fill="x")

        tk.Label(frame, text="Tone inversion animation").pack()
        tk.Scale(frame, from_=0, to=100, orient="horizontal",
                 variable=self.invert_progress, command=self.schedule_update).pack(fill="x")

        tk.Button(frame, text="Invert tone", command=self.animate_inversion).pack(fill="x", pady=3)
        tk.Button(frame, text="Save image", command=self.save_image).pack(fill="x", pady=3)

    def open_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp")]
        )

        if not path:
            return

        self.original_image = Image.open(path).convert("RGB")

        self.preview_image = self.original_image.copy()
        self.preview_image.thumbnail((700, 450))

        self.prepare_hsl_pixels()
        self.update_image()

    def prepare_hsl_pixels(self):
        self.hsl_pixels.clear()

        width, height = self.preview_image.size
        pixels = self.preview_image.load()

        for y in range(height):
            row = []
            for x in range(width):
                r, g, b = pixels[x, y]
                row.append(self.rgb_to_hsl(r, g, b))
            self.hsl_pixels.append(row)

    def schedule_update(self, event=None):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)

        self.after_id = self.root.after(80, self.update_image)

    def update_image(self):
        if self.preview_image is None:
            return

        h_shift = self.h_shift.get()
        s_factor = self.s_value.get() / 100.0
        l_factor = self.l_value.get() / 100.0
        invert_angle = 180 * (self.invert_progress.get() / 100.0)

        width, height = self.preview_image.size
        result = Image.new("RGB", (width, height))
        pixels_out = result.load()

        for y in range(height):
            for x in range(width):
                h, s, l = self.hsl_pixels[y][x]

                new_h = (h + h_shift + invert_angle) % 360
                new_s = self.limit(s * s_factor)
                new_l = self.limit(l * l_factor)

                pixels_out[x, y] = self.hsl_to_rgb(new_h, new_s, new_l)

        self.current_image = result
        self.show_image(result)

    def save_image(self):
        if self.original_image is None:
            messagebox.showwarning("Warning", "No image to save")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg"),
                ("BMP", "*.bmp")
            ]
        )

        if not path:
            return

        saved_image = self.process_full_image()
        saved_image.save(path)

        messagebox.showinfo("Saved", "Image saved successfully")

    def process_full_image(self):
        h_shift = self.h_shift.get()
        s_factor = self.s_value.get() / 100.0
        l_factor = self.l_value.get() / 100.0
        invert_angle = 180 * (self.invert_progress.get() / 100.0)

        width, height = self.original_image.size
        result = Image.new("RGB", (width, height))

        pixels_in = self.original_image.load()
        pixels_out = result.load()

        for y in range(height):
            for x in range(width):
                r, g, b = pixels_in[x, y]

                h, s, l = self.rgb_to_hsl(r, g, b)

                new_h = (h + h_shift + invert_angle) % 360
                new_s = self.limit(s * s_factor)
                new_l = self.limit(l * l_factor)

                pixels_out[x, y] = self.hsl_to_rgb(new_h, new_s, new_l)

        return result

    def rgb_to_hsl(self, r, g, b):
        r = r / 255.0
        g = g / 255.0
        b = b / 255.0

        max_c = max(r, g, b)
        min_c = min(r, g, b)
        delta = max_c - min_c

        l = (max_c + min_c) / 2.0

        if delta == 0:
            h = 0
            s = 0
        else:
            if l < 0.5:
                s = delta / (max_c + min_c)
            else:
                s = delta / (2.0 - max_c - min_c)

            if max_c == r:
                h = 60 * ((g - b) / delta)
                if g < b:
                    h += 360
            elif max_c == g:
                h = 60 * ((b - r) / delta + 2)
            else:
                h = 60 * ((r - g) / delta + 4)

        return h, s, l

    def hsl_to_rgb(self, h, s, l):
        h = h % 360

        if s == 0:
            value = int(round(l * 255))
            return value, value, value

        if l < 0.5:
            q = l * (1 + s)
        else:
            q = l + s - l * s

        p = 2 * l - q

        hk = h / 360.0

        r = self.hue_to_rgb(p, q, hk + 1 / 3)
        g = self.hue_to_rgb(p, q, hk)
        b = self.hue_to_rgb(p, q, hk - 1 / 3)

        return (
            int(round(r * 255)),
            int(round(g * 255)),
            int(round(b * 255))
        )

    def hue_to_rgb(self, p, q, t):
        if t < 0:
            t += 1
        if t > 1:
            t -= 1

        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6

        return p

    def limit(self, value):
        if value < 0:
            return 0
        if value > 1:
            return 1
        return value

    def show_image(self, image):
        self.photo = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.photo, text="")

    def animate_inversion(self):
        self.invert_progress.set(0)
        self.animate_step(0)

    def animate_step(self, value):
        if value > 100:
            return

        self.invert_progress.set(value)
        self.update_image()
        self.root.after(20, lambda: self.animate_step(value + 2))


if __name__ == "__main__":
    root = tk.Tk()
    app = HSLApp(root)
    root.mainloop()