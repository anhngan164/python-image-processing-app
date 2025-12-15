"""
ui.image_canvas
---------------

Clean, single ImageCanvas implementation (tk.Canvas-backed).
Provides: `display(numpy_image)`, pan via mouse drag, mouse-wheel zoom
(cursor-centered) and toolbar zoom methods `zoom_in()` / `zoom_out()`.
"""

import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk

from utils.image_helpers import numpy_to_pil


class ImageCanvas(ctk.CTkFrame):
    """Canvas-backed image display with pan & zoom."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        # PIL Image (original) and display state
        self.image = None
        self._tk_image = None
        self._image_id = None

        # Scale and offsets
        self.scale = 1.0
        self.min_scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0

        # Drag state
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._drag_start_offset_x = 0.0
        self._drag_start_offset_y = 0.0

        # Internal canvas
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Placeholder
        self._placeholder_id = None
        self.show_placeholder()

        # Bind events
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.end_drag)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.bind("<Configure>", lambda e: self._on_resize())

    def show_placeholder(self):
        if self._placeholder_id is not None:
            return
        w = max(200, self.winfo_width())
        h = max(80, self.winfo_height())
        self._placeholder_id = self.canvas.create_text(
            w / 2, h / 2,
            text="Open an image to start...",
            fill="gray50",
            font=("Helvetica", 16),
        )

    def _remove_placeholder(self):
        if self._placeholder_id is not None:
            self.canvas.delete(self._placeholder_id)
            self._placeholder_id = None

    def reset(self):
        self.canvas.delete("all")
        self._tk_image = None
        self._image_id = None
        self.image = None
        self.scale = 1.0
        self.min_scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0
        self._placeholder_id = None
        self.show_placeholder()

    def display(self, numpy_image, fit=True):
        """Display a numpy array image (RGB or gray).

        If `fit` is True (default) the image is fitted & centered in the view.
        If `fit` is False the current view (scale & offsets) is preserved
        so users keep their zoom/pan when the pixel data changes.
        """
        if numpy_image is None:
            return

        self._remove_placeholder()

        # store PIL image
        self.image = numpy_to_pil(numpy_image)

        # ensure canvas has size
        canvas_w = max(1, self.canvas.winfo_width())
        canvas_h = max(1, self.canvas.winfo_height())
        if canvas_w < 10 or canvas_h < 10:
            # try again shortly after widget has been laid out
            self.after(50, lambda: self.display(numpy_image))
            return

        img_w, img_h = self.image.size
        scale_w = (canvas_w - 20) / img_w
        scale_h = (canvas_h - 20) / img_h
        new_min = min(scale_w, scale_h)
        if new_min <= 0:
            new_min = 1.0

        old_scale = getattr(self, "scale", 1.0)
        self.min_scale = new_min

        if fit:
            # Start fitted and centered
            self.scale = self.min_scale
            new_w = int(img_w * self.scale)
            new_h = int(img_h * self.scale)
            self.offset_x = (canvas_w - new_w) / 2
            self.offset_y = (canvas_h - new_h) / 2
        else:
            # preserve current view (scale & offsets)
            # if no previous image shown, initialize to fitted view
            if self._image_id is None:
                self.scale = self.min_scale
                new_w = int(img_w * self.scale)
                new_h = int(img_h * self.scale)
                self.offset_x = (canvas_w - new_w) / 2
                self.offset_y = (canvas_h - new_h) / 2
            else:
                # keep existing scale; ensure it's not absurdly small
                if old_scale < (self.min_scale * 0.1):
                    self.scale = self.min_scale
                else:
                    self.scale = old_scale

        self._update_image()

    def _update_image(self):
        if self.image is None:
            return

        img_w, img_h = self.image.size
        new_w = max(1, int(img_w * self.scale))
        new_h = max(1, int(img_h * self.scale))

        resized = self.image.resize((new_w, new_h), Image.LANCZOS)
        self._tk_image = ImageTk.PhotoImage(resized)

        if self._image_id is None:
            self._image_id = self.canvas.create_image(self.offset_x, self.offset_y, anchor="nw", image=self._tk_image)
        else:
            self.canvas.itemconfig(self._image_id, image=self._tk_image)
            self.canvas.coords(self._image_id, self.offset_x, self.offset_y)

        # clamp offsets so image is centered when smaller, pannable when larger
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()

        if new_w <= canvas_w:
            self.offset_x = (canvas_w - new_w) / 2
        else:
            self.offset_x = min(0, max(self.offset_x, canvas_w - new_w))

        if new_h <= canvas_h:
            self.offset_y = (canvas_h - new_h) / 2
        else:
            self.offset_y = min(0, max(self.offset_y, canvas_h - new_h))

        if self._image_id is not None:
            self.canvas.coords(self._image_id, int(self.offset_x), int(self.offset_y))

    # --- Drag handlers ---
    def start_drag(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        self._drag_start_offset_x = self.offset_x
        self._drag_start_offset_y = self.offset_y

    def do_drag(self, event):
        dx = event.x - self._drag_start_x
        dy = event.y - self._drag_start_y
        self.offset_x = self._drag_start_offset_x + dx
        self.offset_y = self._drag_start_offset_y + dy
        self._update_image()

    def end_drag(self, event):
        return

    # mouse wheel zoom (cursor-centered)
    def _on_mousewheel(self, event):
        # Windows: event.delta positive for up, negative for down
        delta = 1 if event.delta > 0 else -1
        factor = 1.1 if delta > 0 else 0.9
        cx = event.x
        cy = event.y
        self._zoom_at_point(factor, cx, cy)

    def _zoom_at_point(self, factor, cx, cy):
        if self.image is None:
            return

        new_scale = self.scale * factor
        new_scale = max(new_scale, self.min_scale * 0.1)
        new_scale = min(new_scale, 50)

        rel_x = cx - self.offset_x
        rel_y = cy - self.offset_y
        scale_change = new_scale / self.scale

        self.offset_x = cx - rel_x * scale_change
        self.offset_y = cy - rel_y * scale_change

        self.scale = new_scale
        self._update_image()

    # toolbar zooms (centered)
    def zoom_in(self):
        if self.image is None:
            return
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self._zoom_at_point(1.1, w / 2, h / 2)

    def zoom_out(self):
        if self.image is None:
            return
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self._zoom_at_point(0.9, w / 2, h / 2)

    def _on_resize(self):
        if self.image is None:
            if self._placeholder_id is not None:
                w = max(200, self.winfo_width())
                h = max(80, self.winfo_height())
                self.canvas.coords(self._placeholder_id, w / 2, h / 2)
            return

        canvas_w = max(1, self.canvas.winfo_width())
        canvas_h = max(1, self.canvas.winfo_height())
        img_w, img_h = self.image.size
        scale_w = (canvas_w - 20) / img_w
        scale_h = (canvas_h - 20) / img_h
        old_min = self.min_scale
        self.min_scale = min(scale_w, scale_h)
        if self.min_scale <= 0:
            self.min_scale = 1.0

        # if we were at fitted scale before, keep fitting
        if abs(self.scale - old_min) < 1e-6:
            self.scale = self.min_scale
            new_w = int(img_w * self.scale)
            new_h = int(img_h * self.scale)
            self.offset_x = (canvas_w - new_w) / 2
            self.offset_y = (canvas_h - new_h) / 2

        self._update_image()

    # --- View helpers ---
    def get_view(self):
        """Return current view as (scale, offset_x, offset_y)."""
        return (self.scale, self.offset_x, self.offset_y)

    def set_view(self, scale, offset_x, offset_y):
        """Set the view (scale and offsets) and update display."""
        # clamp scale
        try:
            scale = float(scale)
        except Exception:
            scale = self.scale

        self.scale = max(scale, self.min_scale * 0.1)
        self.offset_x = float(offset_x)
        self.offset_y = float(offset_y)
        self._update_image()
