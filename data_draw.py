from PIL import Image, ImageDraw, ImageTk
from tkinter import colorchooser
import tkinter as tk

from data_visual import VisualDesk


DEFAULT_BRUSH_COLOR = "#164425"
DEFAULT_BRUSH_WIDTH = 9


class DrawDesk(VisualDesk):
    def __init__(self) -> None:
        self.brush_color = DEFAULT_BRUSH_COLOR
        self.brush_width = DEFAULT_BRUSH_WIDTH
        self.drawing = False
        self.dragging = False
        self.previous_overlay = None
        self.overlay = None
        super().__init__()
        self.title("Data draw")
        self._make_draw_tools()

    def _make_draw_tools(self) -> None:
        tools = tk.Frame(self, bg="#d8d0bf")
        tools.pack(fill="x", padx=14, pady=(0, 14))
        self.draw_button = tk.Button(tools, text="Draw", command=self.toggle_draw, bg="#f8f4ea", relief="flat", padx=16, pady=7)
        self.draw_button.pack(side="left", padx=(0, 10))
        self.color_button = tk.Button(tools, text="", command=self.choose_color, bg=self.brush_color, width=4, relief="flat")
        self.color_button.pack(side="left", padx=(0, 12))
        self.width_scale = tk.Scale(tools, from_=1, to=24, orient="horizontal", bg="#d8d0bf", highlightthickness=0, command=self.set_width)
        self.width_scale.set(self.brush_width)
        self.width_scale.pack(side="left")
        self.canvas.bind("<ButtonPress-1>", self.start_stroke)
        self.canvas.bind("<B1-Motion>", self.move_stroke)
        self.canvas.bind("<ButtonRelease-1>", self.finish_stroke)
        self.canvas.bind("<ButtonPress-3>", lambda _event: self.stop_draw())
        self.bind("<Control-z>", self.undo)

    def redraw(self) -> None:
        self.base_image = self.make_image()
        self.overlay = Image.new("RGBA", self.base_image.size, (0, 0, 0, 0))
        self.previous_overlay = None
        self.merge_layers()

    def _set_x(self, column: str) -> None:
        self.stop_draw()
        super()._set_x(column)

    def _set_y(self, column: str) -> None:
        self.stop_draw()
        super()._set_y(column)

    def toggle_draw(self) -> None:
        if self.drawing:
            self.stop_draw()
        else:
            self.drawing = True
            self.draw_button.configure(relief="sunken", bg="#4b6f63", fg="#ffffff")
            self.canvas.configure(cursor="pencil")

    def stop_draw(self) -> None:
        self.drawing = False
        self.dragging = False
        if hasattr(self, "draw_button"):
            self.draw_button.configure(relief="flat", bg="#f8f4ea", fg="#000000")
        if hasattr(self, "canvas"):
            self.canvas.configure(cursor="")

    def choose_color(self) -> None:
        selected = colorchooser.askcolor(color=self.brush_color, parent=self)
        if selected and selected[1]:
            self.brush_color = selected[1]
            self.color_button.configure(bg=self.brush_color)

    def set_width(self, value: str) -> None:
        self.brush_width = int(float(value))

    def start_stroke(self, event) -> None:
        if not self.drawing:
            return
        self.dragging = True
        self.previous_overlay = self.overlay.copy()
        self.last_point = (event.x, event.y)
        self.stamp(event.x, event.y)

    def move_stroke(self, event) -> None:
        if not self.drawing or not self.dragging:
            return
        draw = ImageDraw.Draw(self.overlay)
        draw.line([self.last_point, (event.x, event.y)], fill=self.brush_color, width=self.brush_width)
        self.last_point = (event.x, event.y)
        self.merge_layers()

    def finish_stroke(self, _event) -> None:
        self.dragging = False

    def undo(self, _event=None) -> None:
        if self.dragging or self.previous_overlay is None:
            return
        self.overlay = self.previous_overlay.copy()
        self.previous_overlay = None
        self.merge_layers()

    def stamp(self, x: int, y: int) -> None:
        draw = ImageDraw.Draw(self.overlay)
        radius = self.brush_width // 2
        draw.rectangle((x - radius, y - radius, x + radius, y + radius), fill=self.brush_color)
        self.merge_layers()

    def merge_layers(self) -> None:
        self.image = Image.alpha_composite(self.base_image.convert("RGBA"), self.overlay).convert("RGB")
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")


if __name__ == "__main__":
    DrawDesk().mainloop()
