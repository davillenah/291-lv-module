"""Plan of the rooms with their outlets. Drawing only: the positions come from the domain."""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DARK, ACCENT, OPENING = "#1f2a44", "#c0392b", "#7f8c8d"


def _opening_line(room, opening):
    a, b = opening["offset_m"], opening["offset_m"] + opening["width_m"]
    length, width = room["length_m"], room["width_m"]
    return {"south": ((a, b), (0, 0)), "east": ((length, length), (a, b)),
            "north": ((length - a, length - b), (width, width)), "west": ((0, 0), (width - a, width - b))}[opening["wall"]]


def plan(rooms, text, path):
    columns = min(3, len(rooms))
    lines = math.ceil(len(rooms) / columns)
    figure, axes = plt.subplots(lines, columns, figsize=(5 * columns, 4 * lines), squeeze=False)
    for axis in axes.flat[len(rooms):]:
        axis.set_axis_off()
    for axis, room in zip(axes.flat, rooms):
        length, width = room["length_m"], room["width_m"]
        axis.add_patch(plt.Rectangle((0, 0), length, width, fill=False, color=DARK, linewidth=2))
        for opening in room["openings"]:
            xs, ys = _opening_line(room, opening)
            axis.plot(xs, ys, color="white", linewidth=4)
            axis.plot(xs, ys, color=OPENING, linewidth=1, linestyle="--")
        for outlet in room["positions"]:
            axis.plot(outlet["x_m"], outlet["y_m"], "o", color=ACCENT if outlet["free"] else "black", markersize=7)
            axis.annotate(outlet["tag"], (outlet["x_m"], outlet["y_m"]), textcoords="offset points", xytext=(4, 4),
                          fontsize=7, color=DARK)
        axis.set_title(room["name"] or room["id"], color=DARK, fontsize=10, weight="bold")
        margin = 0.08 * max(length, width)
        axis.set_xlim(-margin, length + margin)
        axis.set_ylim(-margin, width + margin)
        axis.set_aspect("equal")
        axis.set_xlabel("x (m)")
        axis.set_ylabel("y (m)")
        axis.grid(alpha=0.3)
    figure.suptitle(text["figure_title"], color=DARK, weight="bold")
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
