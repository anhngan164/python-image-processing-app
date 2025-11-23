import customtkinter as ctk
from PIL import Image, ImageTk
# Import hàm tiện ích chuyển đổi ảnh
from utils.image_helpers import pil_to_ctkimage, numpy_to_pil

class ImageCanvas(ctk.CTkFrame):
    """
    Component Khung hiển thị ảnh ở giữa
    """
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=("gray90", "gray15"), corner_radius=0, **kwargs)
        
        # Label này sẽ chứa ảnh
        self.image_label = ctk.CTkLabel(self, text="", fg_color="transparent")
        self.image_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.placeholder_text = None
        self.show_placeholder() # Hiển thị placeholder ban đầu

    def show_placeholder(self):
        """Hiển thị text hướng dẫn khi chưa có ảnh"""
        if self.placeholder_text is None:
            self.placeholder_text = ctk.CTkLabel(
                self.image_label, 
                text="Open an image to start...",
                font=ctk.CTkFont(size=16),
                text_color="gray50"
            )
            self.placeholder_text.place(relx=0.5, rely=0.5, anchor="center")

    def reset(self):
        """Xóa ảnh và hiển thị lại placeholder"""
        self.image_label.configure(image=None)
        self.image_label.image = None # Xóa tham chiếu
        self.show_placeholder()

    def display(self, numpy_image):
        """
        Hàm này nhận vào mảng NumPy (ảnh), resize và hiển thị.
        """
        if numpy_image is None:
            return

        # Xóa text hướng dẫn nếu có
        if self.placeholder_text:
            self.placeholder_text.destroy()
            self.placeholder_text = None

        try:
            # 1. Chuyển Numpy -> PIL (Đặt tên thống nhất là pil_img)
            pil_img = numpy_to_pil(numpy_image)

            # 2. Tính toán kích thước hiển thị (Responsive)
            # Lấy kích thước hiện tại của khung Canvas
            canvas_w = self.winfo_width()
            canvas_h = self.winfo_height()
            
            # Fallback nếu canvas chưa kịp render
            if canvas_w < 10 or canvas_h < 10: 
                canvas_w, canvas_h = 800, 600 

            # Resize ảnh giữ nguyên tỉ lệ (Aspect Ratio)
            img_ratio = pil_img.width / pil_img.height
            canvas_ratio = canvas_w / canvas_h

            if img_ratio > canvas_ratio:
                new_w = canvas_w - 20 # Trừ padding
                new_h = int(new_w / img_ratio)
            else:
                new_h = canvas_h - 20
                new_w = int(new_h * img_ratio)
            
            # Đảm bảo kích thước > 0
            new_w = max(1, int(new_w))
            new_h = max(1, int(new_h))

            # 3. Tạo CTkImage và hiển thị (Dùng đúng biến pil_img)
            tk_img = pil_to_ctkimage(pil_img, size=(new_w, new_h))
            self.image_label.configure(image=tk_img)
            self.image_label.image = tk_img # Giữ tham chiếu

        except Exception as e:
            print(f"Error in ImageCanvas.display: {e}")