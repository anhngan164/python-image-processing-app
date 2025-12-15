import customtkinter as ctk

class LeftSidebar(ctk.CTkFrame):
    """
    Component Menu chính bên trái (Tabs)
    """
    def __init__(self, master, right_panel_callback=None, **kwargs):
        super().__init__(master, width=260, corner_radius=0, **kwargs)
        
        self.grid_propagate(False)
        self.pack_propagate(False)
        
        self.callback = right_panel_callback
        self.buttons = {} # Dictionary để lưu tham chiếu các nút: {key: button_widget}
        self.active_btn = None # Theo dõi nút nào đang active

        # Tiêu đề
        ctk.CTkLabel(
            self, 
            text="TOOLS MENU", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("gray30", "gray80")
        ).pack(pady=(30, 20))
        
        # --- Tạo các nút điều hướng ---
        self.create_nav_btn("Color Adjustments", "color")
        self.create_nav_btn("Edge Detection", "edge")
        self.create_nav_btn("Noise & Filter", "noise")
        self.create_nav_btn("Background Removal", "bg_cut")
        self.create_nav_btn("Face Detection", 'face_detect')
        self.create_nav_btn("Theme Adjustments", "theme")
        
        # Mặc định active nút đầu tiên
        self.set_active("color")

    def create_nav_btn(self, text, key):
        """Hàm helper tạo nút và lưu vào dict"""
        btn = ctk.CTkButton(
            self, 
            text=text, 
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="transparent", # Mặc định trong suốt
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w",
            command=lambda k=key: self.handle_click(k)
        )
        btn.pack(fill="x", padx=10, pady=5)
        self.buttons[key] = btn
        return btn

    def handle_click(self, key):
        """Xử lý sự kiện click"""
        self.set_active(key)
        
        # Gọi callback sang App (Controller)
        if self.callback:
            self.callback(key)

    def set_active(self, key):
        """Logic đổi màu active (giống class .active trong CSS)"""
        # 1. Reset tất cả nút về trạng thái bình thường
        for k, btn in self.buttons.items():
            btn.configure(fg_color="transparent", text_color=("gray10", "gray90"))
        
        # 2. Highlight nút được chọn
        if key in self.buttons:
            selected_btn = self.buttons[key]
            # Màu xanh dương (hoặc màu theme chính) để báo hiệu đang chọn
            selected_btn.configure(fg_color="#1f6aa5", text_color="white")