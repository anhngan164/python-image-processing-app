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

from processing import color, edges, filters, noise, segmentation, transform, face_detection, theme_adjust
from utils import image_helpers
import numpy as np
from PIL import Image as PILImage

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
        # Face detection reference folder
        self.reference_faces_folder = None
        # Base image for slider operations (brightness/blur)
        self.slider_base_image = None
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
        self.current_theme_strength = 0.5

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
            self.slider_base_image = None
            # Clear history when loading a new image
            self.undo_stack = []
            self.redo_stack = []
            print("Loaded:", img_array.shape)
            # Preserve current view (zoom & pan) when loading — user requested keeping view
            self.image_canvas.display(self.current_image, fit=False)
            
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
            # Normalize stored images to numpy arrays to avoid type/reference issues
            img = self.current_image
            if isinstance(img, PILImage.Image):
                arr = np.array(img)
            else:
                # ensure we have a proper numpy array copy
                arr = np.array(img, copy=True)
            self.undo_stack.append(arr.copy())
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
            self.image_canvas.display(self.current_image, fit=False)
            self.update_image_info()
        else:
            print("WARNING: Cannot reset, no original image loaded.")

    def undo(self):
        """Undo: restore previous image state from undo stack."""
        if not self.undo_stack:
            print("UNDO: nothing to undo")
            return
        try:
            # current -> redo (store as numpy copy)
            if self.current_image is not None:
                cur = self.current_image
                if isinstance(cur, PILImage.Image):
                    cur_arr = np.array(cur)
                else:
                    cur_arr = np.array(cur, copy=True)
                self.redo_stack.append(cur_arr.copy())

            prev = self.undo_stack.pop()
            # restore a copy to avoid aliasing
            self.current_image = np.array(prev, copy=True)
            self.image_canvas.display(self.current_image, fit=False)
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
            # current -> undo (store as numpy copy)
            if self.current_image is not None:
                cur = self.current_image
                if isinstance(cur, PILImage.Image):
                    cur_arr = np.array(cur)
                else:
                    cur_arr = np.array(cur, copy=True)
                self.undo_stack.append(cur_arr.copy())

            nxt = self.redo_stack.pop()
            self.current_image = np.array(nxt, copy=True)
            self.image_canvas.display(self.current_image, fit=False)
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
        self.slider_base_image = None
        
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
        elif selection == "theme":
            self.right_panel.show_theme_adjust_options()

    # --- HELPER: Generic Processing Handler (ĐÂY LÀ HÀM BẠN ĐANG THIẾU) ---
    def apply_processing(self, processing_func, *args):
        if self.current_image is None:
            print("WARNING: No image loaded!")
            return

        try:
            # Clear slider base when applying other processing (unlock for new operation)
            if self.slider_base_image is not None:
                print("Clearing slider base - switching to new operation")
                self.slider_base_image = None
            
            # 0. Lưu trạng thái hiện tại vào undo trước khi thay đổi
            # Capture current view so we can restore it after pixel changes
            try:
                view = self.image_canvas.get_view()
            except Exception:
                view = None

            self._push_undo()
            # sau khi thay đổi, redo stack không còn hợp lệ
            self.redo_stack = []

            # 1. Gọi hàm xử lý từ module processing
            new_image = processing_func(self.current_image, *args)

            # Normalize result to numpy array (some processors may return PIL.Image)
            if isinstance(new_image, PILImage.Image):
                new_image = np.array(new_image)

            # 2. Cập nhật state
            self.current_image = new_image

            # 3. Render lại UI — preserve view
            self.image_canvas.display(self.current_image, fit=False)
            if view is not None:
                try:
                    self.image_canvas.set_view(*view)
                except Exception:
                    pass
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
        """Apply brightness adjustment using slider base image to avoid accumulation."""
        if self.current_image is None:
            return
        
        # Save base image on first slider interaction (lock it for this adjustment session)
        if self.slider_base_image is None:
            self.slider_base_image = self.current_image.copy()
            print(f"Locked base image for brightness adjustment")
        
        try:
            # Capture view before processing
            try:
                view = self.image_canvas.get_view()
            except Exception:
                view = None
            
            # Apply brightness to base image (not accumulated)
            new_image = color.adjust_brightness(self.slider_base_image, value)
            
            # Update current image
            self.current_image = new_image
            
            # Render with preserved view
            self.image_canvas.display(self.current_image, fit=False)
            if view is not None:
                try:
                    self.image_canvas.set_view(*view)
                except Exception:
                    pass
            self.update_image_info()
        except Exception as e:
            print(f"BRIGHTNESS ERROR: {e}")

    def apply_blur(self, value):
        """Apply blur adjustment using slider base image to avoid accumulation."""
        if self.current_image is None:
            return
        
        # Save base image on first slider interaction (lock it for this adjustment session)
        if self.slider_base_image is None:
            self.slider_base_image = self.current_image.copy()
            print(f"Locked base image for blur adjustment")
        
        try:
            # Capture view before processing
            try:
                view = self.image_canvas.get_view()
            except Exception:
                view = None
            
            # Apply blur to base image (not accumulated)
            new_image = color.adjust_blur(self.slider_base_image, value)
            
            # Update current image
            self.current_image = new_image
            
            # Render with preserved view
            self.image_canvas.display(self.current_image, fit=False)
            if view is not None:
                try:
                    self.image_canvas.set_view(*view)
                except Exception:
                    pass
            self.update_image_info()
        except Exception as e:
            print(f"BLUR ERROR: {e}")
    
    def apply_contrast(self, value):
        """Apply contrast adjustment using slider base image to avoid accumulation."""
        # 1. Kiểm tra nếu chưa có ảnh thì thoát
        if self.current_image is None:
            return
        
        # 2. Khóa ảnh gốc (Base Image) khi bắt đầu tương tác với Slider
        # Giống hệt logic của apply_blur
        if self.slider_base_image is None:
            self.slider_base_image = self.current_image.copy()
            print(f"Locked base image for contrast adjustment")
        
        try:
            # 3. Lưu vị trí khung nhìn (Zoom/Pan) hiện tại
            try:
                view = self.image_canvas.get_view()
            except Exception:
                view = None
            
            # 4. Gọi hàm xử lý toán học (backend)
            # Lưu ý: value từ slider thường là string, cần ép kiểu float
            # Gọi hàm adjust_contrast từ module color
            new_image = color.adjust_contrast(self.slider_base_image, float(value))
            
            # 5. Cập nhật ảnh hiện tại
            self.current_image = new_image
            
            # 6. Hiển thị ảnh và khôi phục vị trí khung nhìn
            self.image_canvas.display(self.current_image, fit=False)
            if view is not None:
                try:
                    self.image_canvas.set_view(*view)
                except Exception:
                    pass
            
            # 7. Cập nhật thông tin ảnh (Histogram, Info...)
            self.update_image_info()

        except Exception as e:
            print(f"CONTRAST ERROR: {e}")
    
    def finalize_slider_adjustment(self):
        """Called when slider is released - push to undo stack but keep base locked."""
        if self.slider_base_image is not None:
            # Push the base image to undo (before adjustment)
            try:
                arr = np.array(self.slider_base_image, copy=True)
                self.undo_stack.append(arr.copy())
                if len(self.undo_stack) > self.max_history:
                    self.undo_stack.pop(0)
            except Exception as e:
                print(f"FINALIZE SLIDER ERROR: {e}")
            
            # Clear redo stack
            self.redo_stack = []
            # DON'T clear slider_base_image - keep it locked for continuous adjustment
            print("Slider adjustment saved to undo (base still locked for further adjustments).")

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
        # Pass reference faces folder to face detection
        self.apply_processing(face_detection.detect_faces, self.reference_faces_folder)

    # 5. SEGMENTATION
    def remove_background(self):
        self.apply_processing(segmentation.remove_background)

    # Theme Adjustments
    def update_theme_strength(self, value):
        """Hàm này được gọi mỗi khi kéo thanh trượt"""
        try:
            self.current_theme_strength = float(value)
            # print(f"Theme Strength set to: {self.current_theme_strength}")
        except ValueError:
            pass
    
    def apply_cool_filter(self):
        print(f"Applying Cool Filter with strength: {self.current_theme_strength}")
        self.apply_processing(theme_adjust.cool_filter, self.current_theme_strength)

    def apply_warm_filter(self): 
        print(f"Applying Warm Filter with strength: {self.current_theme_strength}")
        self.apply_processing(theme_adjust.warm_filter, self.current_theme_strength)

    def apply_posterization(self):
        levels = int(2 + ((1 - self.current_theme_strength) * 14))
        print(f"Applying Oil Painting with strength: {self.current_theme_strength}")
        self.apply_processing(theme_adjust.apply_posterization, levels)

    def apply_pixelate(self):
        block_size = int(2 + (( self.current_theme_strength) * 14))
        print(f"Applying Pixelate with strength: {self.current_theme_strength}")
        self.apply_processing(theme_adjust.apply_pixelate, block_size)

    def apply_capcut_filter(self):
        levels = int(2 + (self.current_theme_strength) * 14)
        print(f"Applying CapCut Filter with strength: {self.current_theme_strength}")
        self.apply_processing(theme_adjust.apply_channel_shift, levels)

    # 6. TRANSFORM
    def rotate_left(self):
        self.apply_processing(transform.rotate_left)

    def rotate_right(self):
        self.apply_processing(transform.rotate_right)

    def zoom_in(self):
        """View zoom in: increase canvas zoom (doesn't modify image pixels)."""
        if self.current_image is None:
            return
        # Use the ImageCanvas view zoom so the image can be panned when larger than view
        try:
            self.image_canvas.zoom_in()
        except Exception as e:
            print(f"ZOOM IN ERROR: {e}")

    def zoom_out(self):
        """View zoom out: decrease canvas zoom (doesn't modify image pixels)."""
        if self.current_image is None:
            return
        try:
            self.image_canvas.zoom_out()
        except Exception as e:
            print(f"ZOOM OUT ERROR: {e}")

    def reset_zoom(self):
        """Reset view zoom: refit current image to canvas (100%)."""
        if self.current_image is None:
            return
        try:
            # preserve view per user's preference: do not re-fit, keep current zoom/pan
            self.image_canvas.display(self.current_image, fit=False)
        except Exception as e:
            print(f"RESET ZOOM ERROR: {e}")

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