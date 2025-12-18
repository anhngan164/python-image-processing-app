from rembg import remove
import numpy as np
from PIL import Image

def remove_background(image):
    """
    Xử lý xóa nền và chuẩn hóa định dạng để không bị lỗi hiển thị.
    """
    try:
        # 1. Chuyển đổi Numpy Array sang PIL Image
        if isinstance(image, np.ndarray):
            # Đảm bảo ảnh đầu vào ở định dạng uint8
            if image.dtype != np.uint8:
                image = (image * 255).astype(np.uint8) if image.max() <= 1.0 else image.astype(np.uint8)
            pil_img = Image.fromarray(image)
        else:
            pil_img = image

        # 2. Thực hiện xóa nền
        output_pil = remove(pil_img)

        # 3. CHUẨN HÓA KẾT QUẢ:
        # Chuyển về RGB để tương thích với các hàm xử lý khác trong App 
        # (Hoặc giữ RGBA nếu Canvas của bạn hỗ trợ độ trong suốt)
        output_pil = output_pil.convert("RGB") 
        
        # 4. Trả về Numpy Array với kiểu dữ liệu uint8 chuẩn
        return np.array(output_pil, dtype=np.uint8)

    except Exception as e:
        print(f"SEGMENTATION ERROR: {e}")
        return image

def detect_faces(image):
    print("PROCESSING: Detecting Faces...")
    return image