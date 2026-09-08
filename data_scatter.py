from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk

import dataset


STUDENT_ID = "70226837"
MARKER_STYLE = "h"


class ScatterDesk(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Data scatter")
        self.geometry("1100x740")
        self.configure(bg="#d8d0bf")
        self.x_column = dataset.COUNTABLE_COLUMNS[0]
        self.y_column = dataset.COUNTABLE_COLUMNS[1]
        self.photo = None
        self._make_layout()
        self._redraw()

    def _make_layout(self) -> None:
        top = tk.Frame(self, bg="#263832", height=52)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text=f"Tereshchenko {STUDENT_ID}", bg="#263832", fg="#f5f0df", font=("Segoe UI", 15, "bold")).pack(side="left", padx=18)
        tk.Button(top, text="Save PNG", command=self._save, bg="#c98d5b", relief="flat", padx=16, pady=7).pack(side="right", padx=18)

        body = tk.Frame(self, bg="#d8d0bf")
        body.pack(fill="both", expand=True, padx=14, pady=14)
        left = tk.Frame(body, bg="#e8e2d5")
        left.pack(side="left", fill="y", padx=(0, 10))
        for column in dataset.COUNTABLE_COLUMNS:
            tk.Button(left, text=column, command=lambda name=column: self._select_y(name), bg="#f8f4ea", relief="flat", wraplength=145, padx=8, pady=7).pack(fill="x", pady=(0, 5))

        center = tk.Frame(body, bg="#d8d0bf")
        center.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(center, width=820, height=560, bg="#f8f6ef", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        bottom = tk.Frame(center, bg="#e8e2d5")
        bottom.pack(fill="x", pady=(10, 0))
        for column in dataset.COUNTABLE_COLUMNS:
            tk.Button(bottom, text=column, command=lambda name=column: self._select_x(name), bg="#f8f4ea", relief="flat", wraplength=115, padx=8, pady=7).pack(side="left", fill="x", expand=True, padx=(0, 5))

    def _select_x(self, column: str) -> None:
        self.x_column = column
        self._redraw()

    def _select_y(self, column: str) -> None:
        self.y_column = column
        self._redraw()

    def _make_image(self) -> Image.Image:
        figure, axis = plt.subplots(figsize=(8.2, 5.6), dpi=100)
        figure.patch.set_facecolor("#f8f6ef")
        axis.set_facecolor("#fffdf7")
        colors = np.linspace(0.2, 0.9, len(dataset.df))
        axis.scatter(dataset.df[self.x_column], dataset.df[self.y_column], c=colors, cmap="PuBu", marker=MARKER_STYLE, s=58, alpha=0.86, edgecolors="#1d2a2d", linewidths=0.45)
        axis.set_xlabel(self.x_column)
        axis.set_ylabel(self.y_column)
        axis.set_title("Pair view")
        axis.grid(color="#ded8cb", linestyle=":", linewidth=0.8)
        figure.tight_layout(pad=2)
        data = BytesIO()
        figure.savefig(data, format="png", dpi=100, facecolor=figure.get_facecolor())
        plt.close(figure)
        data.seek(0)
        return Image.open(data).convert("RGB")

    def _redraw(self) -> None:
        self.image = self._make_image()
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")

    def _save(self) -> None:
        target = Path(__file__).with_name(datetime.now().strftime("graph%H_%M_%S.png"))
        self.image.save(target)


if __name__ == "__main__":
    ScatterDesk().mainloop()
