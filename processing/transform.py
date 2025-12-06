import numpy as np
from PIL import Image

def rotate_left(image):
    print("PROCESSING: Rotating Left 90 degrees...")
    # Gợi ý: return np.rot90(image)
    return image

def rotate_right(image):
    print("PROCESSING: Rotating Right 90 degrees...")
    # Gợi ý: return np.rot90(image, -1)
    return image

def zoom(image, factor):
    """
    Zoom ảnh theo tỉ lệ factor.
    factor > 1.0: Phóng to (Zoom in)
    factor < 1.0: Thu nhỏ (Zoom out)

    Kích thước output sẽ GIỮ NGUYÊN bằng kích thước ảnh gốc.
    - Zoom in: phóng to rồi crop giữa.
    - Zoom out: thu nhỏ rồi đặt vào giữa background.
    """
    print(f"PROCESSING: Zooming image with factor {factor}...")

    if factor <= 0:
        raise ValueError("Factor phải lớn hơn 0")

    # --- Chuyển numpy -> PIL Image ---
    if image.ndim == 2:      # ảnh xám
        pil_img = Image.fromarray(image, mode="L")
    else:                    # RGB (project của bạn load_image đã convert RGB)
        pil_img = Image.fromarray(image, mode="RGB")

    # Kích thước gốc
    w, h = pil_img.size

    # Nếu factor = 1.0 thì trả lại luôn cho nhanh
    if abs(factor - 1.0) < 1e-6:
        return np.array(pil_img)

    # --- Resize theo factor ---
    new_w = max(1, int(w * factor))
    new_h = max(1, int(h * factor))

    # Dùng LANCZOS cho chất lượng tốt
    zoomed = pil_img.resize((new_w, new_h), resample=Image.LANCZOS)

    if factor > 1.0:
        # ------ ZOOM IN ------
        # Ảnh lớn hơn => crop phần giữa về size (w, h)
        left   = (new_w - w) // 2
        top    = (new_h - h) // 2
        right  = left + w
        bottom = top + h
        zoomed = zoomed.crop((left, top, right, bottom))
    else:
        # ------ ZOOM OUT ------
        # Ảnh nhỏ hơn => paste vào giữa background size (w, h)
        background = Image.new(pil_img.mode, (w, h))
        left = (w - new_w) // 2
        top  = (h - new_h) // 2
        background.paste(zoomed, (left, top))
        zoomed = background

    # Trả về numpy array
    return np.array(zoomed)
