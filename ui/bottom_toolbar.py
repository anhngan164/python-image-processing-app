import customtkinter as ctk

class BottomToolbar(ctk.CTkFrame):
    """
    Component Thanh công cụ dưới cùng (Zoom, Reset, Rotate...)
    """
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, height=80, corner_radius=0, **kwargs)
        
        self.app = app_instance

        self.grid_propagate(False)
        self.pack_propagate(False)
        
        # Chia khung thành 3 cột (Trái, Giữa, Phải)
        self.grid_columnconfigure((0, 1, 2), weight=1)
        
        # --- CỘT TRÁI: Thông tin kích thước ---
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="w", padx=30)
        
        ctk.CTkLabel(
            left_frame, 
            text="Resolution:", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(side="left")
        
        self.size_label = ctk.CTkLabel(
            left_frame, 
            text=" -- x -- ", 
            font=ctk.CTkFont(size=14),
            text_color="gray40"
        )
        self.size_label.pack(side="left", padx=10)

        # --- CỘT GIỮA: Công cụ Zoom & Rotate ---
        center_frame = ctk.CTkFrame(self, fg_color="transparent")
        center_frame.grid(row=0, column=1, sticky="ns")
        
        def create_tool_btn(text, width=50, name=None, command=None):
            if name is None: name = text
            return ctk.CTkButton(
                center_frame, text=text, width=width, height=40,
                font=ctk.CTkFont(size=16, weight="bold"),
                # Wrap command trong lambda để gọi handle_click
                command=lambda: self.handle_click(name, command)
            )

        # Gắn các hàm logic tương ứng
        create_tool_btn("⟲", width=50, name="Rotate Left", command=self.app.rotate_left).pack(side="left", padx=5, pady=20)
        create_tool_btn("⟳", width=50, name="Rotate Right", command=self.app.rotate_right).pack(side="left", padx=5, pady=20)
        
        ctk.CTkLabel(center_frame, text="|", text_color="gray50").pack(side="left", padx=10)

        create_tool_btn("-", width=50, name="Zoom Out", command=self.app.zoom_out).pack(side="left", padx=5, pady=20)
        #create_tool_btn("100%", width=80, name="Reset Zoom", command=self.app.reset_zoom).pack(side="left", padx=5, pady=20) 
        create_tool_btn("+", width=50, name="Zoom In", command=self.app.zoom_in).pack(side="left", padx=5, pady=20)
        
        # --- CỘT PHẢI: Save/Cancel ---
        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.grid(row=0, column=2, sticky="e", padx=30)
        
        ctk.CTkButton(
            right_frame, 
            text="SAVE RESULT", 
            width=140, 
            height=40,
            fg_color="green", 
            hover_color="darkgreen",
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.handle_click("Save Image", self.app.save_image)
        ).pack(side="left", padx=10)
        
    def update_size(self, width, height):
        self.size_label.configure(text=f"{width} x {height} px")

    def handle_click(self, btn_name, command_func):
        """
        Hàm trung gian xử lý sự kiện click để debug.
        """
        print(f"BOTTOM_TOOLBAR: Button '{btn_name}' clicked.")
        if command_func:
            command_func()
        else:
            print(f"WARNING: No command attached to '{btn_name}'")
