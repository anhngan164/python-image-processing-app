import numpy as np

def to_grayscale(image):
    print("PROCESSING: Executing to_grayscale...")
    # # Kiểm tra nếu ảnh đã là ảnh xám (2 chiều)
    # if len(image.shape) == 2:
    #     return image
    r, g, b = image[:,:,0], image[:,:,1], image[:,:,2]
    image = 0.2989 * r + 0.5870 * g + 0.1140 * b
    return np.round(image) .astype(np.uint8)
    # # Công thức chuẩn: Gray = 0.299*R + 0.587*G + 0.114*B
    # # image là mảng (Height, Width, 3) tương ứng R, G, B
    # r, g, b = image[:,:,0], image[:,:,1], image[:,:,2]
    # gray = 0.299 * r + 0.587 * g + 0.114 * b
    
    # # Chuyển về kiểu uint8 và giữ nguyên số chiều là 3 để hiển thị màu xám đúng trên UI
    # gray = gray.astype(np.uint8)
    
    # # Để hiển thị lại trên Canvas màu (RGB), ta stack 3 kênh giống nhau
    # # Nếu muốn xử lý tiếp dạng 1 kênh, bạn có thể return gray thôi, 
    # # nhưng UI ImageCanvas đang mong đợi ảnh RGB để hiển thị đẹp.
    # return np.stack((gray,)*3, axis=-1)

def to_binary(image):
    print("PROCESSING: Executing to_binary...")
    # 1. Chuyển sang ảnh xám trước
    # if len(image.shape) == 3:
    #     # Tự gọi hàm gray ở trên hoặc tính nhanh
    #     gray = np.dot(image[...,:3], [0.299, 0.587, 0.114])
    # else:
    #     gray = image
        
    # # 2. Ngưỡng (Threshold) - Ví dụ: 127
    # threshold = 127
    # # Tạo mảng True/False, sau đó nhân 255 để thành 0 hoặc 255 (Đen/Trắng)
    # binary = (gray > threshold) * 255
    # binary = binary.astype(np.uint8)
    
    # return np.stack((binary,)*3, axis=-1)

    return image

def adjust_brightness(image, value):
    print(f"PROCESSING: Adjusting brightness by factor {value}...")
    # value: 1.0 là giữ nguyên, >1 là sáng, <1 là tối
    
    # Chuyển sang float để tính toán không bị tràn số (overflow)
    # img_float = image.astype(float)
    
    # # Nhân với hệ số sáng
    # img_adjusted = img_float * value
    
    # # Cắt (Clip) giá trị về khoảng 0-255 để không bị lỗi màu
    # img_adjusted = np.clip(img_adjusted, 0, 255)
    
    # return img_adjusted.astype(np.uint8)

    return image

def adjust_blur(image, value):
    print(f"PROCESSING: Adjusting blur kernel size {value}...")
    # Blur đơn giản dùng Mean Filter (Trung bình cộng)
    # Value càng lớn càng mờ. Value phải là số lẻ (3, 5, 7...)
    
    # k_size = int(value)
    # if k_size < 1: return image
    # if k_size % 2 == 0: k_size += 1 # Đảm bảo số lẻ
    
    # Đây là đoạn code "manual" convolution (tích chập) rất chậm nếu viết for loop.
    # Để nhanh và đơn giản cho demo, ta dùng slicing hoặc thư viện hỗ trợ nếu được.
    # Ở đây mình dùng cv2 cho nhanh, hoặc bạn có thể viết hàm convolution tay (sẽ chậm).
    
    # Cách đơn giản không dùng cv2 (Box Blur):
    # (Lưu ý: Cách này viết thuần NumPy hơi phức tạp cho người mới, 
    # nên dùng cv2 nếu project cho phép dùng 'opencv-python-headless')
    
    # try:
    #     import cv2
    #     return cv2.blur(image, (k_size, k_size))
    # except ImportError:
    #     print("Lỗi: Chưa cài opencv-python-headless. Trả về ảnh gốc.")
    #     return image

    return image