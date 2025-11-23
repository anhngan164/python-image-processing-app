import numpy as np
from PIL import Image
import customtkinter as ctk

def pil_to_ctkimage(pil_image, size=None):
    """
    Chuyển đổi ảnh PIL sang CTkImage để hiển thị trên UI.
    """
    if size:
        # Xử lý tương thích cho các phiên bản Pillow khác nhau
        try:
            resample_method = Image.Resampling.LANCZOS
        except AttributeError:
            resample_method = Image.LANCZOS  # Dành cho phiên bản Pillow cũ
            
        pil_image = pil_image.resize(size, resample_method)
        
    return ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)

def numpy_to_pil(np_array):
    """
    Chuyển đổi mảng NumPy (ảnh) sang ảnh PIL.
    """
    # Đảm bảo mảng là kiểu uint8 (0-255)
    if np_array.dtype != np.uint8:
        # Nếu là float (0.0-1.0 hoặc số thực), clip về 0-255 rồi ép kiểu
        np_array = np.clip(np_array, 0, 255)
        np_array = np_array.astype(np.uint8)

    if np_array.ndim == 2:
        # Ảnh xám (height, width)
        return Image.fromarray(np_array, 'L')
    elif np_array.ndim == 3:
        # Ảnh màu (height, width, 3)
        # Nếu đang là BGR (OpenCV chuẩn) thì cần convert sang RGB
        # Nhưng ở đây ta thống nhất dùng RGB ngay từ đầu load_image nên ok.
        return Image.fromarray(np_array, 'RGB')
    else:
        raise ValueError(f"Không hỗ trợ định dạng mảng NumPy với shape: {np_array.shape}")
    
def save_image_to_file(image_array, file_path):
    """
    Lưu mảng NumPy xuống file ảnh.
    """
    try:
        pil_image = numpy_to_pil(image_array)
        pil_image.save(file_path)
        print(f"UTILS: Saved image to {file_path}")
        return True
    except Exception as e:
        print(f"UTILS ERROR: Could not save image. {e}")
        return False