Image Processor (DO_AN_GK) 📸

Ứng dụng xử lý ảnh trên Desktop được xây dựng bằng Python và CustomTkinter.
Dự án hỗ trợ các tính năng cơ bản như chuyển đổi màu, phát hiện biên (edge detection), lọc nhiễu, và nhận diện khuôn mặt.

🛠 Tech Stack

Ngôn ngữ: Python 3.10+

GUI Framework: CustomTkinter (Modern UI wrapper for Tkinter)

Image Processing: NumPy, Pillow (PIL), OpenCV (cv2)

🚀 Hướng dẫn Cài đặt (Setup Guide)

Dành cho team member mới clone dự án về.

1. Clone dự án

git clone https://github.com/huunganmai/mid-term-image-process.git
cd mid-term-image-process
git checkout develop

2. Tạo môi trường ảo (Virtual Environment)

Windows:

python -m venv venv
.\venv\Scripts\activate

macOS / Linux:

python3 -m venv venv
source venv/bin/activate

3. Cài đặt thư viện (Dependencies)

Chạy lệnh sau để cài đặt các gói cần thiết (customtkinter, numpy, pillow...):

pip install -r requirements.txt

▶️ Cách chạy ứng dụng

Sau khi đã kích hoạt môi trường ảo (venv), chạy lệnh:

python main.py

📂 Cấu trúc thư mục (Project Structure)

do_an_gk/
├── main.py # Entry point (File chạy chính)
├── requirements.txt # Danh sách thư viện
├── ui/ # Folder chứa giao diện (View/Controller)
│ ├── app_window.py # Main Controller & Window
│ ├── left_sidebar.py # Menu bên trái
│ ├── right_panel.py # Panel chức năng bên phải
│ ├── top_toolbar.py # Thanh công cụ trên (Open/Close)
│ ├── bottom_toolbar.py # Thanh công cụ dưới (Zoom/Save)
│ └── image_canvas.py # Khu vực hiển thị ảnh
├── processing/ # Folder chứa logic xử lý ảnh (Service Layer)
│ ├── color.py # Xử lý màu (Gray, Binary...)
│ ├── edges.py # Phát hiện biên (Sobel, Canny...)
│ ├── filters.py # Bộ lọc (Mean, Median...)
│ ├── noise.py # Thêm nhiễu
│ ├── transform.py # Resize, Rotate
│ └── face_detection.py # Nhận diện khuôn mặt
└── utils/ # Các hàm tiện ích (Helper functions)
└── image_helpers.py # Đọc/Ghi/Convert ảnh

✨ Tính năng (Features)

Color Adjustments:

Gray Scale, Binary.

Chỉnh độ sáng (Brightness), độ mờ (Blur).

Edge Detection:

Sobel, Prewitt, Robert, Canny.

Noise & Filter:

Thêm nhiễu: Muối tiêu, Gaussian.

Lọc nhiễu: Trung bình, Trung vị, Gaussian.

Face Detection:

Nhận diện khuôn mặt bằng Haar Cascade.

Transformation:

Zoom In/Out.

Xoay trái/phải.

System:

Open/Save/Close Image.

Giao diện Responsive (tự căn giữa màn hình).

🐛 Troubleshooting

Lỗi ModuleNotFoundError: Quên chưa activate venv hoặc chưa chạy pip install.

Lỗi giao diện bị méo: Thử chỉnh lại độ phân giải màn hình hoặc scale layout của Windows về 100%.

Happy Coding! 💻
