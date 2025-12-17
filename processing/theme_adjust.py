import numpy as np
from PIL import Image

def return_array_from_picture(input_path):
    img = Image.open(input_path)
    img_arr = np.array(img, dtype=np.uint8)
    return img_arr

def warm_filter(input_pic, strength=0.5):

    print("PROCESSING: Executing Warm Tone Filter...")

    if isinstance(input_pic, str):
        arr = return_array_from_picture(input_pic)
    else:
        arr = input_pic

    arr = arr.astype(np.float32)/255.0

    h, w, c = arr.shape
    kernel = np.array([
        [0.0, 0.05, 0.0],
        [0.05, 0.8, 0.05],
        [0.0, 0.05, 0.0]
    ], dtype=np.float32)

    kh, kw = kernel.shape
    pad = kh // 2

    # Tạo ảnh đầu ra (ban đầu là bản copy)
    filtered = np.zeros_like(arr)

    # Padding ảnh để tránh lỗi biên
    padded = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode='reflect')

    # --- Nhân chập từng pixel ---
    for y in range(h):
        for x in range(w):
            for ch in range(c):
                region = padded[y:y+kh, x:x+kw, ch]
                filtered[y, x, ch] = np.sum(region * kernel)

    # --- Hiệu chỉnh tông màu ---
    # Tăng đỏ, giảm xanh dương
    r = filtered[..., 0] * (1 + 0.3 * strength)
    g = filtered[..., 1] * (1 + 0.1 * strength)
    b = filtered[..., 2] * (1 - 0.2 * strength)

    # Gộp lại
    warm = np.stack([r, g, b], axis=-1)
    warm = np.clip(warm, 0, 1)

    # Blend giữa ảnh gốc và ảnh warm
    final = (1 - strength) * arr + strength * warm
    final = np.clip(final, 0, 1)

    print("PROCESSING DONE: Warm Tone Filter applied.")
    return (final * 255).astype(np.uint8)
    # Xuất ra ảnh Pillow
    return Image.fromarray((final * 255).astype(np.uint8))

def cool_filter(input_pic, strength=0.5):
    """
    Áp dụng hiệu ứng 'cool tone' (lạnh) cho ảnh RGB.
    Dựa trên cùng cơ chế với warm_filter: 
    lọc nhẹ bằng kernel + điều chỉnh màu thủ công.
    """
    # --- Chuẩn hóa ---
    print("PROCESSING: Executing Cool Tone Filter...")
    if isinstance(input_pic, str):
        arr = return_array_from_picture(input_pic)
    else:
        arr = input_pic
    
    arr = arr.astype(np.float32) / 255.0
    h, w, c = arr.shape

    # --- Kernel làm mượt nhẹ (giống warm_filter) ---
    kernel = np.array([
        [0.0, 0.05, 0.0],
        [0.05, 0.8, 0.05],
        [0.0, 0.05, 0.0]
    ], dtype=np.float32)

    kh, kw = kernel.shape
    pad = kh // 2

    # --- Khởi tạo và padding ---
    filtered = np.zeros_like(arr)
    padded = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode='reflect')

    # --- Nhân chập từng pixel ---
    for y in range(h):
        for x in range(w):
            for ch in range(c):
                region = padded[y:y+kh, x:x+kw, ch]
                filtered[y, x, ch] = np.sum(region * kernel)

    # --- Hiệu chỉnh tông màu lạnh ---
    r = filtered[..., 0] * (1 - 0.3 * strength)   # giảm đỏ
    g = filtered[..., 1] * (1 + 0.05 * strength)  # tăng nhẹ xanh lá
    b = filtered[..., 2] * (1 + 0.25 * strength)  # tăng xanh dương

    cool = np.stack([r, g, b], axis=-1)
    cool = np.clip(cool, 0, 1)

    # --- Blend với ảnh gốc ---
    final = (1 - strength) * arr + strength * cool
    final = np.clip(final, 0, 1)

    print("PROCESSING DONE: Cool Tone Filter applied.")
    return (final * 255).astype(np.uint8)
    # return Image.fromarray((final * 255).astype(np.uint8))

def vintage_filter(arr, strength=0.5):
    arr = arr.astype(np.float32) / 255.0
    h, w, c = arr.shape

    # Kernel làm mềm ảnh nhẹ để tạo cảm giác "film"
    kernel = np.array([
        [0.0, 0.05, 0.0],
        [0.05, 0.8, 0.05],
        [0.0, 0.05, 0.0]
    ], dtype=np.float32)
    
    kh, kw = kernel.shape
    pad = kh // 2
    filtered = np.zeros_like(arr)
    padded = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode='reflect')

    # Convolution đơn giản
    for y in range(h):
        for x in range(w):
            for ch in range(c):
                region = padded[y:y+kh, x:x+kw, ch]
                filtered[y, x, ch] = np.sum(region * kernel)

    # --- Áp dụng tone vintage ---
    # Vintage = giảm xanh dương, tăng đỏ và một chút vàng (đỏ + xanh lá)
    r = filtered[..., 0] * (1 + 0.20 * strength)
    g = filtered[..., 1] * (1 + 0.35 * strength)
    b = filtered[..., 2] * (1 - 0.30 * strength)

    # Thêm ánh vàng nhẹ (vàng = R + G)
    warm_tone = np.stack([
        r,
        g * 0.80 + r * 0.15,
        b
    ], axis=-1)

    # Giảm contrast nhẹ để tạo cảm giác cũ
    mean = np.mean(warm_tone, axis=(0,1), keepdims=True)
    warm_tone = mean + (warm_tone - mean) * (1 - 0.2 * strength)

    # Blend giữa ảnh gốc và ảnh vintage
    final = (1 - strength) * arr + strength * warm_tone
    final = np.clip(final, 0, 1)

    return Image.fromarray((final * 255).astype(np.uint8))

def apply_pixelate(image_array, block_size):
    """
    Tạo hiệu ứng Pixel Art (Mosaic) bằng cách chia ảnh thành các khối 
    và tô cả khối bằng màu trung bình.
    
    :param image_array: Mảng NumPy (height, width, 3) của ảnh
    :param block_size: Kích thước của mỗi "pixel" lớn (ví dụ: 8, 16)
    :return: Mảng NumPy của ảnh đã xử lý
    """
    print("PROCESSING: Executing Pixelate Filter...")
    # Đảm bảo block_size là số nguyên và > 0
    block_size = max(1, int(block_size))
    
    height, width, channels = image_array.shape
    
    # Tạo một mảng đầu ra
    output_array = np.zeros_like(image_array)

    # --- Xử lý từng pixel (theo khối) ---
    # Lặp qua từng khối (block)
    for y in range(0, height, block_size):
        for x in range(0, width, block_size):
            
            # Xác định ranh giới của khối
            y_end = min(y + block_size, height)
            x_end = min(x + block_size, width)
            
            # Lấy ra khối ảnh
            block = image_array[y:y_end, x:x_end]
            
            # Tính màu trung bình của khối (cho cả 3 kênh R, G, B)
            # np.mean(block, axis=(0, 1)) tính trung bình theo chiều y và x
            avg_color = np.mean(block, axis=(0, 1)).astype(np.uint8)
            
            # Tô màu trung bình này cho TẤT CẢ các pixel trong khối
            for i in range(y, y_end):
                for j in range(x, x_end):
                    output_array[i, j] = avg_color
    print("PROCESSING DONE: Pixelate Filter Applied.")
    return Image.fromarray(output_array.astype(np.uint8))

def apply_posterization(input_pic, num_levels):
    """
    Giảm số lượng tông màu trong ảnh (Posterization).
    
    :param image_array: Mảng NumPy (height, width, 3) của ảnh
    :param num_levels: Số lượng "bậc" màu cho mỗi kênh (ví dụ: 2, 4, 8)
    :return: Mảng NumPy của ảnh đã xử lý
    """
    print("PROCESSING: Executing Oil Painting Filter...")

    if isinstance(input_pic, str):
        image_array = return_array_from_picture(input_pic)
    else:
        image_array = input_pic
    
    num_levels = max(2, int(num_levels)) # Cần ít nhất 2 bậc (ví dụ: 0 và 255)
    
    height, width, channels = image_array.shape
    output_array = np.zeros_like(image_array)

    # Tính toán kích thước của một "bậc" màu
    # (256 / num_levels)
    step = 256 // num_levels

    # --- Xử lý từng pixel ---
    for y in range(height):
        for x in range(width):
            for c in range(channels): # Xử lý từng kênh R, G, B
                
                original_value = image_array[y, x, c]
                
                # Chia giá trị pixel cho kích thước bậc, lấy số nguyên
                # rồi nhân lại để "làm tròn" về bậc gần nhất
                quantized_value = (original_value // step) * step
                
                # Có thể cộng thêm (step // 2) để lấy giá trị giữa bậc,
                # nhưng cách trên đơn giản và phổ biến hơn
                
                output_array[y, x, c] = quantized_value

    print("PROCESSING DONE: Oil Painting Filter Applied")
                
    return Image.fromarray(output_array.astype(np.uint8))

def apply_channel_shift(image_array, shift_amount):
    """
    Tạo hiệu ứng "Glitch" đơn giản bằng cách dịch chuyển các kênh màu (R, G, B)
    lệch đi so với nhau.
    
    :param image_array: Mảng NumPy (height, width, 3) của ảnh
    :param shift_amount: Số pixel bị dịch chuyển (ví dụ: 10)
    :return: Mảng NumPy của ảnh đã xử lý
    """
    print("PROCESSING: Executing Capcut Filter...")
    shift_amount = int(shift_amount)
    height, width, channels = image_array.shape
    output_array = np.zeros_like(image_array)

    # --- Xử lý từng pixel ---
    for y in range(height):
        for x in range(width):
            
            # --- Cho kênh Đỏ (Red - index 0) ---
            # Lấy pixel từ bên trái 'shift_amount'
            # Dùng max(..., 0) để không bị lấy chỉ số âm
            x_r = max(x - shift_amount, 0)
            r = image_array[y, x_r, 0]
            
            # --- Cho kênh Xanh lá (Green - index 1) ---
            # Giữ nguyên
            g = image_array[y, x, 1]
            
            # --- Cho kênh Xanh dương (Blue - index 2) ---
            # Lấy pixel từ bên phải 'shift_amount'
            # Dùng min(..., width - 1) để không vượt quá chiều rộng ảnh
            x_b = min(x + shift_amount, width - 1)
            b = image_array[y, x_b, 2]
            
            # Gán pixel mới
            output_array[y, x] = [r, g, b]
    print("PROCESSING DONE: Capcut Filter Applied.")
            
    return Image.fromarray(output_array.astype(np.uint8))