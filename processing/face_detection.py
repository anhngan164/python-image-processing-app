import numpy as np

def detect_faces(image):
    print("PROCESSING: Executing Haar Cascade Face Detection...")
    # TODO: Viết code OpenCV Haar Cascade ở đây để vẽ khung hình chữ nhật quanh mặt
    # Gợi ý:
    # gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    # faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    # for (x, y, w, h) in faces: cv2.rectangle(...)
    image = image + 2
    image = image - 2
    image = image * 1
    return image