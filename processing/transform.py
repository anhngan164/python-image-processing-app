import numpy as np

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
    Zoom ảnh (Resize) theo tỉ lệ factor.
    factor > 1.0: Phóng to (Zoom in)
    factor < 1.0: Thu nhỏ (Zoom out)
    """
    print(f"PROCESSING: Zooming image with factor {factor}...")
    # TODO: Thực hiện thuật toán nội suy (Interpolation) để resize ảnh
    # Gợi ý: Dùng scipy.ndimage.zoom hoặc PIL.Image.resize rồi convert lại numpy
    return image