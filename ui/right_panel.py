import customtkinter as ctk
from tkinter import filedialog

class RightPanel(ctk.CTkFrame):
    """
    Component Khung chứa các tùy chọn bên phải
    """
    def __init__(self, master, app_instance, **kwargs):
        super().__init__(master, width=280, corner_radius=0, **kwargs)
        
        self.app = app_instance # Lưu tham chiếu Controller
        
        self.grid_propagate(False)
        self.pack_propagate(False)
        
        # Tiêu đề
        self.title_label = ctk.CTkLabel(
            self, 
            text="OPTIONS", 
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("gray30", "gray80")
        )
        self.title_label.pack(pady=(30, 20))

        # Container chứa nội dung thay đổi
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=15)

    def clear_widgets(self):
        """Xóa sạch UI cũ trước khi render UI mới"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # --- SỰ KIỆN HANDLE CLICK ---
    def handle_click(self, btn_name, command_func):
        """
        Hàm trung gian xử lý sự kiện click.
        Giúp debug dễ dàng hơn và kiểm soát luồng gọi hàm.
        """
        print(f"RIGHT_PANEL: Button '{btn_name}' clicked.")
        if command_func:
            # Gọi hàm logic từ Controller
            command_func()
        else:
            print(f"WARNING: No command attached to '{btn_name}'")

    # --- CÁC HÀM RENDER GIAO DIỆN ---

    def show_color_options(self):
        self.clear_widgets()
        self.title_label.configure(text="COLOR ADJUST")
        
        self.add_section_label("Color Conversion")
        # Sử dụng lambda để bọc hàm handle_click
        self.add_button("To Gray Scale", command=lambda: self.handle_click("Gray Scale", self.app.apply_gray_scale))
        self.add_button("To Binary (B&W)", command=lambda: self.handle_click("Binary", self.app.apply_binary))
        
        self.add_section_label("Adjustments")
        self.add_label("Brightness:")
        brightness_slider = self.add_slider(from_=-50, to=50, command=self.app.apply_brightness, step=1, 
                       on_release=self.app.finalize_slider_adjustment)
        brightness_slider.set(0)  # Set default to 0 (no brightness change)
        
        self.add_label("Blur Intensity:")
        blur_slider = self.add_slider(from_=1, to=21, command=self.app.apply_blur, step=1,
                       on_release=self.app.finalize_slider_adjustment)
        blur_slider.set(1)  # Set default to 1 (no blur)

        self.add_label("Contrast:")
        contrast_slider = self.add_slider(from_=0.5, to=2.0, command=self.app.apply_contrast, step=0.1, 
                                  on_release=self.app.finalize_slider_adjustment)
        contrast_slider.set(1.0)  # Set default to 1.0 (no contrast change)

    def show_edge_options(self):
        self.clear_widgets()
        self.title_label.configure(text="EDGE DETECT")
        
        self.add_section_label("Edge Algorithms")
        self.add_button("Sobel Operator", command=lambda: self.handle_click("Sobel", self.app.apply_sobel))
        self.add_button("Prewitt Operator", command=lambda: self.handle_click("Prewitt", self.app.apply_prewitt))
        self.add_button("Robert Cross", command=lambda: self.handle_click("Robert", self.app.apply_robert))
        self.add_button("Canny Edge", command=lambda: self.handle_click("Canny", self.app.apply_canny))

    def show_noise_options(self):
        self.clear_widgets()
        self.title_label.configure(text="NOISE & FILTER")
        
        self.add_section_label("Add Noise")
        self.add_button("Salt & Pepper", command=lambda: self.handle_click("Salt Pepper", self.app.add_salt_pepper_noise))
        self.add_button("Gaussian Noise", command=lambda: self.handle_click("Gaussian Noise", self.app.add_gaussian_noise))
        
        self.add_section_label("Apply Filters")
        self.add_button("Mean Filter", command=lambda: self.handle_click("Mean Filter", self.app.apply_mean_filter))
        self.add_button("Median Filter", command=lambda: self.handle_click("Median Filter", self.app.apply_median_filter))
        self.add_button("Gaussian Filter", command=lambda: self.handle_click("Gaussian Filter", self.app.apply_gaussian_filter))

    def show_face_detection_options(self):
        self.clear_widgets()
        self.title_label.configure(text="FACE DETECT")
        
        self.add_section_label("Detection")
        self.add_button("Detect Faces (Haar)", command=lambda: self.handle_click("Detect Faces", self.app.detect_faces))
        
        # Reference faces folder picker
        self.add_section_label("Reference Faces")
        
        # Display current folder path
        self.ref_folder_label = ctk.CTkLabel(
            self.content_frame,
            text="No folder selected",
            font=ctk.CTkFont(size=11),
            text_color="gray50",
            wraplength=240,
            anchor="w"
        )
        self.ref_folder_label.pack(fill="x", pady=(5, 5))
        
        # Button to select folder
        self.add_button(
            "Choose Reference Folder",
            command=lambda: self.handle_click("Select Folder", self._select_reference_folder),
            fg_color="#2c3e50",
            hover_color="#34495e"
        )
        
        # ctk.CTkLabel(
        #     self.content_frame, 
        #     text="Draws rectangles around\ndetected faces.",
        #     font=ctk.CTkFont(size=12, slant="italic"),
        #     text_color="gray50"
        # ).pack(pady=10)

    def show_segmentation_options(self):
        self.clear_widgets()
        self.title_label.configure(text="BACKGROUND")
        
        self.add_section_label("Segmentation")
        self.add_button("Remove Background", 
                        command=lambda: self.handle_click("Remove BG", self.app.remove_background), 
                        fg_color="#e74c3c", hover_color="#c0392b")
        
        ctk.CTkLabel(
            self.content_frame, 
            text="Note: This uses simple\nthresholding or algorithms\nto separate object.",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="gray50"
        ).pack(pady=10)

    def show_theme_adjust_options(self):
        self.clear_widgets()
        self.title_label.configure(text="THEME ADJUST")

        self.add_label("Themes Intensity: ")
        # Slider đi từ 0.0 đến 1.0
        # command=self.app.update_theme_strength: Gọi hàm cập nhật biến mỗi khi kéo
        slider = self.add_slider(
            from_=0.0, to=1.0, 
            step=0.05, 
            command=self.app.update_theme_strength
        )
        # Set giá trị hiển thị ban đầu khớp với biến trong App
        slider.set(self.app.current_theme_strength)

        self.add_section_label("Apply Themes")
        self.add_button("Cool Tone", 
                        command=lambda: self.handle_click("Cool Tone", self.app.apply_cool_filter),
                        fg_color="#76A3E6", hover_color="#3498db")
        self.add_button("Warm Tone", 
                        command=lambda: self.handle_click("Warm Tone", self.app.apply_warm_filter),
                        fg_color="#FF7D29", hover_color="#AD4907")
        self.add_button("Oil Painting", 
                        command=lambda: self.handle_click("Oil Painting", self.app.apply_posterization),
                        fg_color="#903D9D", hover_color="#602469")
        self.add_button("Pixelate", 
                        command=lambda: self.handle_click("Pixelate", self.app.apply_pixelate),
                        fg_color="#95A5A6", hover_color="#7f8c8d")
        self.add_button("Capcut Filter",
                        command=lambda: self.handle_click("Capcut Filter", self.app.apply_capcut_filter),
                        fg_color="#2ECC71", hover_color="#27ae60")
        
        ctk.CTkLabel(
            self.content_frame, 
            text="Tip: Adjust the slider above,\nthen click a button to apply.",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="gray50"
        ).pack(pady=20)

    # --- HELPER METHODS ---
    
    def add_section_label(self, text):
        ctk.CTkLabel(
            self.content_frame, text=text, anchor="w",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(fill="x", pady=(15, 5))

    def add_label(self, text):
        ctk.CTkLabel(self.content_frame, text=text, anchor="w").pack(fill="x", pady=(5, 0))

    def add_button(self, text, command, fg_color=None, hover_color=None):
        # Lưu ý: 'command' ở đây đã là lambda bọc handle_click rồi
        btn = ctk.CTkButton(
            self.content_frame, text=text, command=command, height=35
        )
        if fg_color: btn.configure(fg_color=fg_color)
        if hover_color: btn.configure(hover_color=hover_color)
        btn.pack(fill="x", pady=5)
        return btn

    def add_slider(self, from_, to, command=None, step=None, on_release=None):
        """
        Tạo slider với tuỳ chọn `step` (kích thước chia nhỏ nhất).
        - Nếu `step` được cung cấp, sẽ tính `number_of_steps` cho CTkSlider.
        - `step` có thể là số thực (ví dụ 1/20) hoặc số nguyên.
        - `on_release`: callback được gọi khi thả chuột (để finalize adjustment).
        """
        # Slider không cần click handler kiểu nút, nó trả về value liên tục
        slider_kwargs = {}
        if step is not None:
            # Tính số chia (số bước) dựa trên khoảng và kích thước bước
            try:
                total_range = float(to) - float(from_)
                steps = int(round(total_range / float(step)))
                if steps > 0:
                    slider_kwargs['number_of_steps'] = steps
            except Exception:
                # Nếu có lỗi chuyển đổi, bỏ qua number_of_steps
                pass

        slider = ctk.CTkSlider(self.content_frame, from_=from_, to=to, command=command, **slider_kwargs)
        slider.pack(fill="x", pady=5)
        
        # Bind release event if callback provided
        if on_release is not None:
            slider.bind("<ButtonRelease-1>", lambda e: on_release())
        
        return slider

    def _select_reference_folder(self):
        """Open folder picker dialog for reference faces."""
        folder_path = filedialog.askdirectory(
            title="Select Reference Faces Folder",
            mustexist=True
        )
        
        if folder_path:
            # Update app state
            self.app.reference_faces_folder = folder_path
            
            # Update UI label to show selected path
            # Truncate path if too long for display
            display_path = folder_path
            if len(display_path) > 35:
                display_path = "..." + display_path[-32:]
            
            if hasattr(self, 'ref_folder_label'):
                self.ref_folder_label.configure(
                    text=display_path,
                    text_color=("gray10", "gray90")
                )
            
            print(f"REFERENCE FOLDER: {folder_path}")