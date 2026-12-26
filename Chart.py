import colorsys
import tkinter as tk
from math import hypot, isfinite


class TelemetryChart(tk.Canvas):
    """Draw each lap in recording order, using its measured lap distances."""

    def __init__(self, parent, session):
        super().__init__(parent, background="white", highlightthickness=0)
        self.session = session
        self.full_range = session.distance_range
        if self.full_range[1] == 0:
            self.full_range = (0.0, 1.0)
        self.view = self.full_range
        self.parameter = session.parameters[0]
        self.visible = set(session.laps)
        self.colors = {}
        for index, lap in enumerate(sorted(session.laps)):
            rgb = colorsys.hsv_to_rgb((0.59 + index * 0.618034) % 1, 0.8, 0.72)
            self.colors[lap] = "#%02x%02x%02x" % tuple(round(c * 255) for c in rgb)
        self.drag_origin = None
        self.points = []
        self.bind("<Configure>", lambda event: self.redraw())
        self.bind("<MouseWheel>", self.zoom)
        self.bind("<Button-4>", self.zoom)
        self.bind("<Button-5>", self.zoom)
        self.bind("<ButtonPress-1>", self.start_pan)
        self.bind("<B1-Motion>", self.pan)
        self.bind("<ButtonRelease-1>", self.end_pan)
        self.bind("<Double-Button-1>", self.reset)
        self.bind("<Motion>", self.hover)
        self.bind("<Leave>", lambda event: self.delete("tooltip"))

    @property
    def bounds(self):
        return 64, 32, max(65, self.winfo_width() - 34), max(33, self.winfo_height() - 60)

    def redraw(self):
        self.delete("all")
        self.points.clear()
        left, top, right, bottom = self.bounds
        start, end = self.view
        values = [value for lap in self.visible for value in self.session.laps[lap][self.parameter]
                  if isfinite(value)]
        low, high = (min(values), max(values)) if values else (0, 1)
        padding = (high - low) * 0.04 or 0.5
        low, high = low - padding, high + padding
        for i in range(6):
            fraction = i / 5
            x = left + fraction * (right - left)
            y = bottom - fraction * (bottom - top)
            self.create_line(left, y, right, y, fill="#dddddd")
            self.create_text(left - 6, y, anchor="e", text=f"{low + fraction * (high - low):.4g}")
            self.create_text(x, bottom + 14, text=f"{start + fraction * (end - start):.2f}".rstrip("0").rstrip("."))
        for lap in sorted(self.visible):
            data = self.session.laps[lap]
            segment = []
            for distance, value in zip(data["distance"], data[self.parameter]):
                if not isfinite(value):
                    self.draw_segment(segment, lap)
                    segment = []
                    continue
                x = left + (distance - start) / (end - start) * (right - left)
                y = bottom - (value - low) / (high - low) * (bottom - top)
                segment.extend((x, y))
                if left <= x <= right:
                    self.points.append((x, y, lap, distance, value))
            self.draw_segment(segment, lap)
        # Cover the line portions outside the horizontal viewport.
        self.create_rectangle(0, top, left, bottom, fill="white", outline="", tags="margin")
        self.create_rectangle(right, top, self.winfo_width(), bottom, fill="white", outline="")
        for item in self.find_all():
            if self.type(item) == "text":
                self.tag_raise(item)
        self.create_line(left, top, left, bottom, right, bottom)
        self.create_text(left, top / 2, anchor="w", text=self.parameter)
        self.create_text((left + right) / 2, bottom + 39, text="Distance (m)")

    def draw_segment(self, coords, lap):
        if len(coords) >= 4:
            self.create_line(*coords, fill=self.colors[lap], width=1.5)
        elif coords:
            x, y = coords
            self.create_oval(x-2, y-2, x+2, y+2, fill=self.colors[lap], outline="")

    def set_view(self, start, span):
        lower, upper = self.full_range
        span = min(span, upper - lower)
        start = max(lower, min(start, upper - span))
        self.view = start, start + span
        self.redraw()

    def zoom(self, event):
        left, _, right, _ = self.bounds
        fraction = max(0, min(1, (event.x - left) / (right - left)))
        start, end = self.view
        factor = 0.8 if event.num == 4 or event.delta > 0 else 1.25
        span = max((self.full_range[1] - self.full_range[0]) / 10000, (end - start) * factor)
        self.set_view(start + fraction * (end - start - span), span)

    def start_pan(self, event):
        self.drag_origin = event.x, self.view

    def pan(self, event):
        if self.drag_origin:
            x, (start, end) = self.drag_origin
            left, _, right, _ = self.bounds
            self.set_view(start + (x - event.x) * (end - start) / (right - left), end - start)

    def end_pan(self, event):
        self.drag_origin = None

    def reset(self, event):
        self.drag_origin = None
        self.view = self.full_range
        self.redraw()

    def hover(self, event):
        self.delete("tooltip")
        if not self.points or self.drag_origin:
            return
        nearest = min(self.points, key=lambda p: hypot(p[0] - event.x, p[1] - event.y))
        x, y, lap, distance, value = nearest
        if hypot(x - event.x, y - event.y) > 10:
            return
        side = "e" if x > self.winfo_width() / 2 else "w"
        text = self.create_text(x + (-8 if side == "e" else 8), y, anchor=side,
                                text=f"Lap {lap}   {distance:g} m   {self.parameter} {value:g}",
                                tags="tooltip")
        box = self.create_rectangle(*self.bbox(text), fill="white", outline=self.colors[lap], tags="tooltip")
        self.tag_lower(box, text)
