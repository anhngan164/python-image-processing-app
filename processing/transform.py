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
    img = np.array(image)

    # Xử lý grayscale hoặc RGB
    if img.ndim == 2:     # grayscale
        H, W = img.shape
        C = None
    else:                 # RGB
        H, W, C = img.shape

    # ---- ZOOM IN ----
    if factor > 1:
        f = int(factor)

        if img.ndim == 2:
            return img.repeat(f, axis=0).repeat(f, axis=1)

        else:  # RGB
            return img.repeat(f, axis=0).repeat(f, axis=1)

    # ---- ZOOM OUT ----
    elif factor < 1:

        step = int(1 / factor)

        if img.ndim == 2:
            return img[::step, ::step]

        else:  # RGB
            return img[::step, ::step]

    return img