import customtkinter as ctk
from tkinter import filedialog, messagebox
import numpy as np
from PIL import Image

# Import các component
from .top_toolbar import TopToolbar
from .left_sidebar import LeftSidebar
from .image_canvas import ImageCanvas
from .right_panel import RightPanel
from .bottom_toolbar import BottomToolbar

from processing import color, edges, filters, noise, segmentation, transform, face_detection
from utils import image_helpers

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Image Processor (DO_AN_GK)")
        self.geometry("1400x900")
    
        # --- STATE MANAGEMENT ---
        self.original_image = None
        self.current_image = None
        self.current_zoom = 1.0   # <--- thêm dòng này
        # History stacks for undo/redo (store image numpy arrays)
        self.undo_stack = []
        self.redo_stack = []
        self.max_history = 20
        # --- SETUP UI ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(expand=True, fill="both")

        self.main_container.grid_rowconfigure(0, weight=0) 
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_rowconfigure(2, weight=0)
        
        self.main_container.grid_columnconfigure(0, weight=0)
        self.main_container.grid_columnconfigure(1, weight=1)
        self.main_container.grid_columnconfigure(2, weight=0)

        # --- COMPONENT INIT ---
        self.top_toolbar = TopToolbar(self.main_container, app_instance=self)
        self.top_toolbar.grid(row=0, column=0, columnspan=3, sticky="nsew")
        
        self.left_sidebar = LeftSidebar(
            self.main_container, 
            right_panel_callback=self.on_sidebar_click 
        )
        self.left_sidebar.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        
        self.image_canvas = ImageCanvas(self.main_container)
        self.image_canvas.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        
        self.right_panel = RightPanel(self.main_container, app_instance=self)
        self.right_panel.grid(row=1, column=2, sticky="nsew", padx=0, pady=0)

        self.bottom_toolbar = BottomToolbar(self.main_container, app_instance=self)
        self.bottom_toolbar.grid(row=2, column=0, columnspan=3, sticky="nsew")

        self.on_sidebar_click("color")

    # --- LOGIC METHODS ---

    def load_image(self, file_path):
        try:
            pil_image = Image.open(file_path)
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            img_array = np.array(pil_image)
            self.original_image = img_array.copy()
            self.current_image = img_array.copy()
            self.current_zoom = 1.0   # <--- thêm dòng này
            # Clear history when loading a new image
            self.undo_stack = []
            self.redo_stack = []
            print("Loaded:", img_array.shape)
            self.image_canvas.display(self.current_image)
            
            if hasattr(self.bottom_toolbar, 'update_size'):
                h, w, _ = img_array.shape
                self.bottom_toolbar.update_size(w, h)

        except Exception as e:
            print(f"Load Error: {e}")
    
    def update_image_info(self):
        if hasattr(self.bottom_toolbar, 'update_size') and self.current_image is not None:
            h, w, _ = self.current_image.shape
            self.bottom_toolbar.update_size(w, h)

    # --- HISTORY / UNDO-REDO / RESET ---
    def _push_undo(self):
        """Push current image to undo stack (make a copy)."""
        if self.current_image is None:
            return
        try:
            self.undo_stack.append(self.current_image.copy())
            # limit history
            if len(self.undo_stack) > self.max_history:
                self.undo_stack.pop(0)
        except Exception as e:
            print(f"UNDO PUSH ERROR: {e}")

    def reset_image(self):
        """Khôi phục ảnh về trạng thái gốc ban đầu.

        Ghi nhận trạng thái hiện tại vào undo để có thể hoàn tác nếu cần.
        """
        if self.original_image is not None:
            print("ACTION: Resetting image to original state.")
            # save current to undo
            self._push_undo()
            # clear redo
            self.redo_stack = []
            self.current_image = self.original_image.copy()
            self.image_canvas.display(self.current_image)
            self.update_image_info()
        else:
            print("WARNING: Cannot reset, no original image loaded.")

    def undo(self):
        """Undo: restore previous image state from undo stack."""
        if not self.undo_stack:
            print("UNDO: nothing to undo")
            return
        try:
            # current -> redo
            if self.current_image is not None:
                self.redo_stack.append(self.current_image.copy())

            prev = self.undo_stack.pop()
            self.current_image = prev
            self.image_canvas.display(self.current_image)
            self.update_image_info()
            print("UNDO: restored previous state")
        except Exception as e:
            print(f"UNDO ERROR: {e}")

    def redo(self):
        """Redo: restore image from redo stack."""
        if not self.redo_stack:
            print("REDO: nothing to redo")
            return
        try:
            # current -> undo
            if self.current_image is not None:
                self.undo_stack.append(self.current_image.copy())

            nxt = self.redo_stack.pop()
            self.current_image = nxt
            self.image_canvas.display(self.current_image)
            self.update_image_info()
            print("REDO: reapplied state")
        except Exception as e:
            print(f"REDO ERROR: {e}")
    
    def close_image(self):
        """Reset ứng dụng về trạng thái ban đầu"""
        if self.current_image is None:
            return
            
        print("SYSTEM: Closing image...")
        self.original_image = None
        self.current_image = None
        
        # Xóa ảnh trên Canvas
        self.image_canvas.reset()
        
        # Reset thông tin kích thước ở bottom toolbar
        if hasattr(self.bottom_toolbar, 'update_size'):
            self.bottom_toolbar.update_size(0, 0)
            
    def on_sidebar_click(self, selection):
        """
        Router: Điều hướng hiển thị RightPanel dựa trên menu được chọn
        """
        print(f"Switching to tab: {selection}")
        
        if selection == "color":
            self.right_panel.show_color_options()
        elif selection == "edge":
            self.right_panel.show_edge_options()
        elif selection == "noise":
            self.right_panel.show_noise_options()
        elif selection == "bg_cut":
            self.right_panel.show_segmentation_options()
        elif selection == "face_detect":
            self.right_panel.show_face_detection_options()

    # --- HELPER: Generic Processing Handler (ĐÂY LÀ HÀM BẠN ĐANG THIẾU) ---
    def apply_processing(self, processing_func, *args):
        if self.current_image is None:
            print("WARNING: No image loaded!")
            return

        try:
            # 0. Lưu trạng thái hiện tại vào undo trước khi thay đổi
            self._push_undo()
            # sau khi thay đổi, redo stack không còn hợp lệ
            self.redo_stack = []

            # 1. Gọi hàm xử lý từ module processing
            new_image = processing_func(self.current_image, *args)

            # 2. Cập nhật state
            self.current_image = new_image

            # 3. Render lại UI
            self.image_canvas.display(self.current_image)
            self.update_image_info()
            
        except Exception as e:
            print(f"PROCESSING ERROR: {e}")
    
    # --- ACTION HANDLERS ---

    # 1. COLOR
    def apply_gray_scale(self):
        self.apply_processing(color.to_grayscale)

    def apply_binary(self):
        self.apply_processing(color.to_binary)

    def apply_brightness(self, value):
        self.apply_processing(color.adjust_brightness, value)

    def apply_blur(self, value):
        self.apply_processing(color.adjust_blur, value)

    # 2. EDGE
    def apply_sobel(self):
        self.apply_processing(edges.sobel)

    def apply_prewitt(self):
        self.apply_processing(edges.prewitt)

    def apply_robert(self):
        self.apply_processing(edges.robert)

    def apply_canny(self):
        self.apply_processing(edges.canny)

    # 3. NOISE & FILTER
    def add_salt_pepper_noise(self):
        self.apply_processing(noise.add_salt_pepper)

    def add_gaussian_noise(self):
        self.apply_processing(noise.add_gaussian)

    def apply_mean_filter(self):
        self.apply_processing(filters.apply_mean)

    def apply_median_filter(self):
        self.apply_processing(filters.apply_median)

    def apply_gaussian_filter(self):
        self.apply_processing(filters.apply_gaussian)

    # 4. FACE DETECTION
    def detect_faces(self):
        # SỬA: Gọi từ module face_detection thay vì segmentation
        self.apply_processing(face_detection.detect_faces)

    # 5. SEGMENTATION
    def remove_background(self):
        self.apply_processing(segmentation.remove_background)

    # 6. TRANSFORM
    def rotate_left(self):
        self.apply_processing(transform.rotate_left)

    def rotate_right(self):
        self.apply_processing(transform.rotate_right)

    def zoom_in(self):
        """Phóng to ảnh (Zoom in)"""
        if self.original_image is None:
            return
        # Save current to undo and clear redo
        self._push_undo()
        self.redo_stack = []

        ZOOM_STEP = 1.2          # mỗi lần tăng 20%
        self.current_zoom *= ZOOM_STEP
        self.current_zoom = min(self.current_zoom, 10.0)  # giới hạn zoom tối đa x10

        # Zoom dựa trên ảnh gốc để không bị giảm chất lượng
        new_img = transform.zoom(self.original_image, self.current_zoom)
        self.current_image = new_img

        self.image_canvas.display(self.current_image)
        self.update_image_info()

    def zoom_out(self):
        """Thu nhỏ ảnh (Zoom out)"""
        if self.original_image is None:
            return
        # Save current to undo and clear redo
        self._push_undo()
        self.redo_stack = []

        ZOOM_STEP = 1.2          # cùng step với zoom_in
        self.current_zoom /= ZOOM_STEP
        self.current_zoom = max(self.current_zoom, 0.2)  # không cho nhỏ hơn 20% ảnh gốc

        new_img = transform.zoom(self.original_image, self.current_zoom)
        self.current_image = new_img

        self.image_canvas.display(self.current_image)
        self.update_image_info()

    def reset_zoom(self):
        """Khôi phục về mức zoom 1.0 (ảnh gốc)"""
        if self.original_image is not None:
            # save current state so user can undo this action
            self._push_undo()
            self.redo_stack = []
            print("VIEW: Reset Zoom (Revert to Original)")
            self.current_zoom = 1.0
            # dùng luôn ảnh gốc
            self.current_image = self.original_image.copy()
            self.image_canvas.display(self.current_image)
            self.update_image_info()

    # 7. SAVE
    def save_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image to save!")
            return

        # Mở hộp thoại lưu file, mặc định là .png
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG file", "*.png"), 
                ("JPEG file", "*.jpg"), 
                ("All Files", "*.*")
            ],
            title="Save Processed Image"
        )
        
        if file_path:
            # Gọi hàm save từ utils
            success = image_helpers.save_image_to_file(self.current_image, file_path)
            
            if success:
                messagebox.showinfo("Success", "Image saved successfully!")
            else:
                messagebox.showerror("Error", "Failed to save image!")