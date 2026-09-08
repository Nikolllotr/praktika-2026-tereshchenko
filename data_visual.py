from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk
from tkinter import ttk

import dataset


MARKER_STYLE = "h"
DEFAULT_CMAP = "PuBu"
CMAPS = ["viridis", "plasma", "inferno", "magma", "cividis", "Greys", "Purples", "Blues", "Greens", "Oranges", "Reds", "YlOrBr", "YlOrRd", "OrRd", "PuRd", "RdPu", "BuPu", "GnBu", "PuBu", "YlGnBu", "PuBuGn", "BuGn", "YlGn", "binary", "gist_yarg", "spring", "summer", "autumn", "winter"]


class VisualDesk(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Data visual")
        self.geometry("1100x740")
        self.configure(bg="#d8d0bf")
        self.columns = dataset.COUNTABLE_COLUMNS + dataset.CATEGORY_COLUMNS
        self.x_column = self.columns[0]
        self.y_column = self.columns[1]
        self.cmap_name = DEFAULT_CMAP
        self.photo = None
        self._make_layout()
        self.redraw()

    def _make_layout(self) -> None:
        top = tk.Frame(self, bg="#263832", height=52)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="Tereshchenko 70226837", bg="#263832", fg="#f5f0df", font=("Segoe UI", 15, "bold")).pack(side="left", padx=18)
        self.cmap_box = ttk.Combobox(top, values=CMAPS, state="readonly", width=15)
        self.cmap_box.set(self.cmap_name)
        self.cmap_box.bind("<<ComboboxSelected>>", self._set_cmap)
        self.cmap_box.pack(side="left", padx=18)
        tk.Button(top, text="Save PNG", command=self.save, bg="#c98d5b", relief="flat", padx=16, pady=7).pack(side="right", padx=18)

        body = tk.Frame(self, bg="#d8d0bf")
        body.pack(fill="both", expand=True, padx=14, pady=14)
        left = tk.Frame(body, bg="#e8e2d5")
        left.pack(side="left", fill="y", padx=(0, 10))
        for column in self.columns:
            tk.Button(left, text=column, command=lambda name=column: self._set_y(name), bg="#f8f4ea", relief="flat", wraplength=145, padx=8, pady=6).pack(fill="x", pady=(0, 5))

        center = tk.Frame(body, bg="#d8d0bf")
        center.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(center, width=820, height=560, bg="#f8f6ef", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        bottom = tk.Frame(center, bg="#e8e2d5")
        bottom.pack(fill="x", pady=(10, 0))
        for column in self.columns:
            tk.Button(bottom, text=column, command=lambda name=column: self._set_x(name), bg="#f8f4ea", relief="flat", wraplength=92, padx=5, pady=6).pack(side="left", fill="x", expand=True, padx=(0, 4))

    def _set_cmap(self, _event=None) -> None:
        self.cmap_name = self.cmap_box.get()
        self.redraw()

    def _set_x(self, column: str) -> None:
        self.x_column = column
        self.redraw()

    def _set_y(self, column: str) -> None:
        self.y_column = column
        self.redraw()

    def make_image(self) -> Image.Image:
        figure, axis = plt.subplots(figsize=(8.2, 5.6), dpi=100)
        figure.patch.set_facecolor("#f8f6ef")
        axis.set_facecolor("#fffdf7")
        self._draw(axis)
        figure.tight_layout(pad=2)
        data = BytesIO()
        figure.savefig(data, format="png", dpi=100, facecolor=figure.get_facecolor())
        plt.close(figure)
        data.seek(0)
        return Image.open(data).convert("RGB")

    def _draw(self, axis) -> None:
        cmap = plt.get_cmap(self.cmap_name)
        x_cat = self.x_column in dataset.CATEGORY_COLUMNS
        y_cat = self.y_column in dataset.CATEGORY_COLUMNS
        if self.x_column == self.y_column and not x_cat:
            axis.hist(dataset.df[self.x_column], bins=10, color=cmap(0.68), edgecolor="#263832")
            axis.set_xlabel(self.x_column)
            axis.set_ylabel("records")
            axis.set_title("Distribution")
        elif self.x_column == self.y_column and x_cat:
            values = dataset.df[self.x_column].value_counts().sort_index()
            axis.pie(values, labels=[str(v) for v in values.index], autopct="%1.1f%%", colors=cmap(np.linspace(0.2, 0.9, len(values))), startangle=90)
            axis.set_title(self.x_column)
        elif x_cat and not y_cat:
            values = dataset.df[self.x_column].value_counts().sort_index()
            axis.bar([str(v) for v in values.index], values.to_numpy(), color=cmap(np.linspace(0.2, 0.9, len(values))))
            axis.set_xlabel(self.x_column)
            axis.set_ylabel("records")
            axis.set_title("Category volume")
        elif not x_cat and y_cat:
            keys = sorted(dataset.df[self.y_column].dropna().unique())
            rows = [dataset.df.loc[dataset.df[self.y_column] == key, self.x_column] for key in keys]
            box = axis.boxplot(rows, labels=[str(key) for key in keys], patch_artist=True)
            for patch, color in zip(box["boxes"], cmap(np.linspace(0.2, 0.9, len(rows)))):
                patch.set_facecolor(color)
            axis.set_xlabel(self.y_column)
            axis.set_ylabel(self.x_column)
            axis.set_title("Values inside categories")
        else:
            axis.scatter(dataset.df[self.x_column], dataset.df[self.y_column], c=np.linspace(0.2, 0.9, len(dataset.df)), cmap=cmap, marker=MARKER_STYLE, s=58, alpha=0.86, edgecolors="#1d2a2d", linewidths=0.45)
            axis.set_xlabel(self.x_column)
            axis.set_ylabel(self.y_column)
            axis.set_title("Pair view")
        axis.grid(color="#ded8cb", linestyle=":", linewidth=0.8)

    def redraw(self) -> None:
        self.image = self.make_image()
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")

    def save(self) -> None:
        self.image.save(Path(__file__).with_name(datetime.now().strftime("graph%H_%M_%S.png")))


if __name__ == "__main__":
    VisualDesk().mainloop()
