import numpy as np

def to_grayscale(image):
    print("PROCESSING: Executing to_grayscale...")
    if len(image.shape) == 2:
        gray = image.astype(np.uint8)
    else:
        r,g,b = image[:,:,0], image[:,:,1], image[:,:,2]
        gray = np.round(0.2989*r + 0.5870*g + 0.1140*b).astype(np.uint8)

    image = np.stack((gray,)*3, axis=-1)
    return image


def to_binary(image):
    print("PROCESSING: Executing to_binary...")
    r,g,b = image[:,:,0], image[:,:,1], image[:,:,2]
    gray = (0.299*r + 0.587*g + 0.114*b).astype(np.uint8)
    binary = (gray > 127) * 255
    image = np.stack((binary.astype(np.uint8),)*3, axis=-1)
    return image

def mean_filter(image, ksize=3):
    if ksize < 2:
        return image

    # 1. Chuẩn bị
    pad = ksize // 2
    h, w, c = image.shape
    
    # Chuyển sang float để tính tổng không bị tràn số (overflow)
    img_float = image.astype(np.float64)
    
    # Pad ảnh để giữ nguyên kích thước sau khi lọc (mode 'reflect' hoặc 'edge' nhìn tự nhiên hơn)
    img_pad = np.pad(img_float, ((pad, pad), (pad, pad), (0, 0)), mode='edge')

    # 2. Tính toán Vector hóa (Vectorized Calculation)
    
    # Bước A: Tính tổng dọc (Vertical Sum) cho tất cả các cột cùng lúc
    # cumsum theo trục 0 (chiều cao)
    cumsum_y = np.cumsum(img_pad, axis=0)
    
    # Tính hiệu giữa biên dưới và biên trên của cửa sổ trượt
    # Kết quả là tổng các pixel trong dải dọc kích thước ksize
    # Dòng i của diff_y sẽ tương ứng với tổng vùng từ hàng i đến i+ksize trong ảnh pad
    diff_y = cumsum_y[ksize:, :, :] - cumsum_y[:-ksize, :, :]

    # Bước B: Tính tổng ngang (Horizontal Sum) trên kết quả của Bước A
    # cumsum theo trục 1 (chiều rộng)
    cumsum_x = np.cumsum(diff_y, axis=1)
    
    # Tính hiệu giữa biên phải và biên trái
    # Kết quả là tổng các pixel trong vùng ksize x ksize
    diff_x = cumsum_x[:, ksize:, :] - cumsum_x[:, :-ksize, :]

    # 3. Tính trung bình và chuẩn hóa
    # Chia cho tổng số điểm ảnh trong kernel
    mean_val = diff_x / (ksize * ksize)
    
    # Chuyển lại về uint8 để hiển thị ảnh
    return np.clip(mean_val, 0, 255).astype(np.uint8)

def adjust_blur(image, value):
    print(f"PROCESSING: Applying blur with kernel size {value}...")
    k = int(value)
    
    # Return original image if kernel size is 1 (no blur)
    if k <= 1:
        return image
    
    # Ensure kernel size is odd
    if k % 2 == 0:
        k += 1
    
    # Apply mean filter once (not 3 times to avoid excessive blur)
    blur = mean_filter(image, k)
    
    return blur


def adjust_brightness(image, value):
    print(f"PROCESSING: Adjusting brightness by {value}...")
    bright = image.astype(float) + value
    image = np.clip(bright, 0, 255).astype(np.uint8)
    return image

def adjust_contrast(image, factor):
    print(f"PROCESSING: Adjusting contrast by factor {factor}...")
    
    # Chuyển sang float để tính toán không bị tràn số
    img_float = image.astype(float)
    
    # Công thức: (Pixel - 128) * factor + 128
    # 128 là điểm trung hòa (mid-point)
    contrasted = (img_float - 128) * factor + 128
    
    # Cắt giá trị thừa (clip) và chuyển về uint8
    return np.clip(contrasted, 0, 255).astype(np.uint8)


