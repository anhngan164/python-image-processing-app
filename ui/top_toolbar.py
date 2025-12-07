import customtkinter as ctk
from tkinter import filedialog

class TopToolbar(ctk.CTkFrame):
    """
    Component Thanh công cụ trên cùng
    Chứa nút: Open Image, Save Image
    """
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, height=80, corner_radius=0, **kwargs)

        # Ngăn Toolbar co lại
        self.grid_propagate(False)
        self.pack_propagate(False)
        
        # Lưu tham chiếu đến App chính để gọi hàm load_image
        self.app = app_instance

        # Nút Open
        self.btn_open = ctk.CTkButton(
            self, 
            text="Open Image", 
            font=ctk.CTkFont(size=14, weight="bold"),
            width=100,
            height=40,
            command=self.open_image_dialog
        )
        self.btn_open.pack(side="left", padx=10, pady=5)

        # Nút Close
        self.btn_close = ctk.CTkButton(
            self, 
            text="Close Image", 
            width=120,
            height=40, # Nút cao hơn
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#c0392b", # Màu đỏ
            hover_color="#e74c3c",
            command=self.app.close_image 
        )
        self.btn_close.pack(side="left", padx=10, pady=20)

        # Nút Reset Image
        self.btn_reset = ctk.CTkButton(
            self,
            text="Reset Image",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=40,
            fg_color="#c0392b", # Màu đỏ
            hover_color="#e74c3c",
            command=self.app.reset_image
        )
        self.btn_reset.pack(side="right", padx=10, pady=5)

        # Nút Redo
        self.btn_redo = ctk.CTkButton(
            self,
            text="Redo",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=100,
            height=40,
            command=self.app.redo
        )
        self.btn_redo.pack(side="right", padx=10, pady=5)

        # Nút Undo
        self.btn_undo = ctk.CTkButton(
            self,
            text="Undo",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=100,
            height=40,
            command=self.app.undo
        )
        self.btn_undo.pack(side="right", padx=10, pady=5)

        # Label tiêu đề (Optional)
        # self.label_title = ctk.CTkLabel(self, text="Image Processor v1.0", text_color="gray50")
        # self.label_title.pack(side="right", padx=20)

    def open_image_dialog(self):
        """Mở hộp thoại chọn file"""
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        
        if file_path:
            print(f"Selected: {file_path}")
            # Gọi hàm của App Controller để xử lý ảnh
            self.app.load_image(file_path)