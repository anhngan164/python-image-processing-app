import numpy as np
import cv2
from PIL import Image
import os
import shutil
import struct

def readNamesFromFolder(folder_path):
    # 1. Định nghĩa các phần mở rộng hợp lệ
    valid_ext = [".jpg", ".jpeg", ".png", ".bmp", ".gif"]

    # 2. Lọc danh sách file trong thư mục theo phần mở rộng
    files = os.listdir(folder_path)
    image_files = [f for f in files if os.path.splitext(f)[1].lower() in valid_ext]

    # 3. Tạo danh sách tên có và không có phần mở rộng
    names_with_ext = image_files
    names_without_ext = [os.path.splitext(f)[0] for f in image_files]

    return names_with_ext, names_without_ext


def recreate_folder(folder_path):
    # Nếu thư mục đã tồn tại → xóa toàn bộ nội dung
    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)
        print(f"Thu muc ton tai, dang xoa thu muc: {folder_path}")

    # Tạo lại thư mục mới
    os.makedirs(folder_path)
    print(f"Da tao thu muc: {folder_path}")

def crop_face_to_square(input_data, output_path, w, h):
    # --- 1. Đọc ảnh ---
    img = None
    if isinstance(input_data, str):
        # Nếu là đường dẫn file
        img = cv2.imread(input_data)
    elif isinstance(input_data, np.ndarray):
        # Nếu đã là mảng ảnh (từ App chuyển sang)
        # Lưu ý: App dùng RGB, OpenCV dùng BGR. Cần convert nếu cần thiết.
        img = input_data.copy()
        # OpenCV xử lý BGR, nếu ảnh từ PIL (RGB) thì cần convert, 
        # nhưng ở đây ta chỉ cần convert sang GRAY ngay sau đó nên không quá quan trọng.
    if img is None:
        print(f"Lỗi: không thể đọc ảnh {input_data}")
        return None

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # --- 2. Nạp mô hình nhận diện khuôn mặt ---
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    if len(faces) == 0:
        print("Không phát hiện được khuôn mặt nào!")
        return None

    # --- 3. Chọn khuôn mặt lớn nhất ---
    x, y, w_face, h_face = max(faces, key=lambda rect: rect[2] * rect[3])

    # --- 4. Thu nhỏ vùng phát hiện để loại bỏ khoảng trắng ---
    padding_x = int(w_face * 0.1)  # co 8% hai bên
    padding_y = int(h_face * 0.15)  # co 12% trên dưới

    x += padding_x
    y += padding_y
    w_face -= 2 * padding_x
    h_face -= 2 * padding_y

    # --- 5. Tạo khung vuông quanh khuôn mặt ---
    size = int(max(w_face, h_face) * 1.0)  # nới nhẹ 5% để lấy vừa khít
    cx, cy = x + w_face // 2, y + h_face // 2

    x1 = max(cx - size // 2, 0)
    y1 = max(cy - size // 2, 0)
    x2 = min(cx + size // 2, img.shape[1])
    y2 = min(cy + size // 2, img.shape[0])

    face_crop = img[y1:y2, x1:x2]

    # --- 6. Resize về kích thước cố định ---
    face_resized = cv2.resize(face_crop, (w, h), interpolation=cv2.INTER_AREA)

    # --- 7. Chuyển sang grayscale và lưu ---
    face_resized = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(output_path, face_resized)
    print(f"Đã lưu ảnh vuông {w}x{h} vào: {output_path}")


def generateGrayPixelFile(image_path, output_dat):
    img = Image.open(image_path).convert("L")
    pixels = np.array(img, dtype=np.uint8)

    with open(output_dat, "wb") as f:
        pixels.tofile(f)
    
    h, w = pixels.shape
    print(f"Width_crop={w}, Height_crop={h}")

def createGrayPixelFile(picture_input_path, picture_output_path, gray_output_dat, w, h):
    crop_face_to_square(picture_input_path, picture_output_path, w, h)
    generateGrayPixelFile(picture_output_path, gray_output_dat)

def apply_kernel(img, kernel):
    """Convolution giữa ảnh và kernel"""
    kh, kw = kernel.shape
    pad = kh // 2
    padded = np.pad(img, pad, mode='constant', constant_values=0)
    result = np.zeros_like(img, dtype=int)

    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            region = padded[i:i+kh, j:j+kw]
            result[i, j] = np.abs(np.sum(region * kernel))

    return result


def apply_all_kernels(img):
    """Trả về mảng 3D (4 feature map)"""
    kernel_Horizontal = np.array([
        [0, 0, 0, 0, 0],
        [1, 1, 1, 1, 1],
        [0, 0, 0, 0, 0],
        [-1, -1, -1, -1, -1],
        [0, 0, 0, 0, 0]
    ], dtype=int)

    kernel_Vertical = np.array([
        [0, 1, 0, -1, 0],
        [0, 1, 0, -1, 0],
        [0, 1, 0, -1, 0],
        [0, 1, 0, -1, 0],
        [0, 1, 0, -1, 0]
    ], dtype=int)

    kernel_P = np.array([
        [0, 0, 0, 1, 0],
        [0, 1, 1, 0, -1],
        [0, 1, 0, -1, 0],
        [1, 0, -1, -1, 0],
        [0, -1, 0, 0, 0]
    ], dtype=int)

    kernel_M = np.array([
        [0, -1, 0, 0, 0],
        [1, 0, -1, -1, 0],
        [0, 1, 0, -1, 0],
        [0, 1, 1, 0, -1],
        [0, 0, 0, 1, 0]
    ], dtype=int)

    kernels = [kernel_Horizontal, kernel_P, kernel_Vertical, kernel_M]
    return np.stack([apply_kernel(img, k) for k in kernels], axis=0)

def generate_bin_HVPM(img, FEATURE_NUM):
    """
    Sinh mảng nhị phân 3D (H, P, V, M) theo ngưỡng median động
    """
    feature_maps = apply_all_kernels(img)
    max_map = np.max(feature_maps, axis=0)
    bin_arr = np.zeros_like(feature_maps, dtype=np.uint8)

    # ====== Bước 1: Tính ngưỡng động TH(x,y) theo median ======
    H, W = img.shape
    diffs = []

    # n có 4 giá trị (-2, -1, 0, 1)
    # m có 5 giá trị (-2, -1, 0, 1, 2)
    for n in range(-2, 2):
        for m in range(-2, 3):
            # Sai khác ngang Hnm
            Hnm = np.abs(
                np.roll(img, shift=-(n+1), axis=0) - np.roll(img, shift=-n, axis=0)
            )
            Hnm = np.roll(Hnm, shift=-m, axis=1)

            # Sai khác dọc Vnm
            Vnm = np.abs(
                np.roll(img, shift=-(n+1), axis=1) - np.roll(img, shift=-n, axis=1)
            )
            Vnm = np.roll(Vnm, shift=-m, axis=0)

            diffs.append(Hnm)
            diffs.append(Vnm)

    diff_stack = np.stack(diffs, axis=0)
    med_map = np.median(diff_stack, axis=0)
    TH = med_map * 5  # công thức (6)

    # ====== Bước 2: Áp dụng điều kiện cực đại & ngưỡng ======
    for d in range(FEATURE_NUM):
        bin_arr[d] = np.where(
            (feature_maps[d] == max_map) & (feature_maps[d] > TH),
            1, 0
        )

    return bin_arr

def sum_of_subarr(arr, x, y, SUB_VECTO_SIZE):
    """Cộng tổng 16×16"""
    sub = arr[x:x+SUB_VECTO_SIZE, y:y+SUB_VECTO_SIZE]
    return np.sum(sub).astype(np.uint8)


def generate_Feature_Vecto(w, h, input_file, output_file, FEATURE_NUM, SUB_VECTO_SIZE):
    #output_file = f"pixel_vecto/{output_name}.dat"

    # Đọc ảnh xám từ file nhị phân
    img = np.fromfile(input_file, dtype=np.uint8).reshape((h, w))

    # Tạo 3D feature binary
    bin_arr = generate_bin_HVPM(img, FEATURE_NUM)

    num_sub = w // SUB_VECTO_SIZE
    feature_vect = []

    for d in range(FEATURE_NUM):
        for i in range(num_sub):
            for j in range(num_sub):
                val = sum_of_subarr(bin_arr[d], i*SUB_VECTO_SIZE, j*SUB_VECTO_SIZE, SUB_VECTO_SIZE)
                feature_vect.append(val)

    np.array(feature_vect, dtype=np.uint8).tofile(output_file)

def absolute_value(a: int) -> int:
    return abs(a)

def manhattan_distance(w, h, input_vecto_path, template_vecto_path, FEATURE_NUM=4, SUB_VECTO_SIZE=16):
    s = 0
    # Kiểm tra và mở file nhị phân
    try:
        with open(input_vecto_path, "rb") as f_input, open(template_vecto_path, "rb") as f_template:
            # Số phần tử cần đọc
            total = FEATURE_NUM * (w // SUB_VECTO_SIZE) * (h // SUB_VECTO_SIZE)

            for _ in range(total):
                temp_input = struct.unpack("B", f_input.read(1))[0]
                temp_template = struct.unpack("B", f_template.read(1))[0]
                diff = temp_input - temp_template
                s += absolute_value(diff)

    except FileNotFoundError:
        print(f"Fail to open file: {input_vecto_path} or {template_vecto_path}")
        return -1

    return s

def identity_input(name_list, sample_vecto_path_folder, input_path, w, h, FEATURE_NUM=4, SUB_VECTO_SIZE=16):

    print("=====================")
    # Tính khoảng cách đến người đầu tiên
    path = f"{sample_vecto_path_folder}/{name_list[0]}.dat"
    min_dist = manhattan_distance(w, h, input_path, path, FEATURE_NUM, SUB_VECTO_SIZE)
    best_name = name_list[0]
    print(f"Distance to {name_list[0]}: {min_dist}")

    # So sánh với những người còn lại
    for i in range(1, len(name_list)):
        path = f"{sample_vecto_path_folder}/{name_list[i]}.dat"
        temp = manhattan_distance(w, h, input_path, path, FEATURE_NUM, SUB_VECTO_SIZE)
        print(f"Distance to {name_list[i]}: {temp}")

        if temp < min_dist:
            min_dist = temp
            best_name = name_list[i]

    return best_name

def detect_faces_test(img, sample_path):
    input_pic = img
    WIDTH = 64
    HEIGHT = 64
    KERNEL_SIZE = 5
    FEATURE_NUM = 4
    SUB_VECTO_SIZE = 16

    sample_path = sample_path + "/"
    name_with_ext, name_without_ext = readNamesFromFolder(sample_path);
    length = len(name_with_ext)

    util_face_detect_folder_path = "./utils/face_detection_utils/"
    input_img_path = "./utils/face_detection_utils/input_image"

    util_gray_pic = util_face_detect_folder_path + "gray_picture"
    util_gray_pixel_dat = util_face_detect_folder_path + "gray_pixel_dat"
    util_pixel_vecto = util_face_detect_folder_path + "pixel_vecto"

    recreate_folder(util_gray_pic)
    recreate_folder(util_gray_pixel_dat)
    recreate_folder(util_pixel_vecto)
    recreate_folder(input_img_path)


    for i in range (length):
        createGrayPixelFile(
            sample_path + name_with_ext[i],
            f"{util_gray_pic}/{name_without_ext[i]}.jpeg",
            f"{util_gray_pixel_dat}/{name_without_ext[i]}.dat",
            WIDTH,
            HEIGHT
        )
        
    createGrayPixelFile(
        input_pic, 
        f"{input_img_path}/input.jpeg", 
        f"{input_img_path}/input.dat", 
        WIDTH, HEIGHT)

    for name in name_without_ext:
        print(f"Generating feature vector for {name} ...")
        generate_Feature_Vecto(
            WIDTH, HEIGHT, 
            f"{util_gray_pixel_dat}/{name}.dat", 
            f"{util_pixel_vecto}/{name}.dat",
            FEATURE_NUM, SUB_VECTO_SIZE)

    generate_Feature_Vecto(
        WIDTH, HEIGHT, 
        f"{input_img_path}/input.dat", 
        f"{input_img_path}/input.dat",
        FEATURE_NUM, SUB_VECTO_SIZE)
    
    print("Generating feature vector for input image")


    most_similar_name = identity_input(name_without_ext, 
                                       util_pixel_vecto, 
                                       f"{input_img_path}/input.dat", 
                                       WIDTH, HEIGHT,
                                       FEATURE_NUM, SUB_VECTO_SIZE)
    print(f"Input picture is most similar to {most_similar_name}")

def detect_faces(image, sample_path):
    print("PROCESSING: Executing Face Detection...")
    # TODO: Viết code OpenCV Haar Cascade ở đây để vẽ khung hình chữ nhật quanh mặt
    # Gợi ý:
    # gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    # faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    # for (x, y, w, h) in faces: cv2.rectangle(...)
    detect_faces_test(image, sample_path)
    
    return image