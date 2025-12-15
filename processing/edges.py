import numpy as np
from scipy.ndimage import gaussian_filter
def sobel(image):
            print("PROCESSING: Executing Sobel Edge Detection...")
            image = np.array(image,dtype=np.float64)
            if image.ndim == 3:
                   r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
                   image = 0.2989 * r + 0.5870 * g + 0.1140 * b  # ra ảnh 2D
            final_image = np.zeros((len(image),len(image[0])))
            gx = np.zeros((len(image),len(image[0])))
            gy = np.zeros((len(image),len(image[0])))


            for i in range(1, len(image)-1): # Height
                 for j in range(1, len(image[0]) - 1): # Width
                     gx[i][j] = (image[i - 1][j - 1] + 2*image[i][j - 1] + image[i + 1][j - 1]) - (image[i - 1][j + 1] + 2*image[i][j + 1] + image[i +
        1][j + 1])
                     gy[i][j] = (image[i - 1][j - 1] + 2*image[i - 1][j] + image[i - 1][j + 1]) - (image[i + 1][j - 1] + 2*image[i + 1][j] + image[i +
        1][j + 1])
                     final_image[i][j] = min(255, np.sqrt(gx[i][j]**2 + gy[i][j]**2))

            return final_image

def prewitt(image):
            print("PROCESSING: Executing Prewitt Edge Detection...")
            image = np.array(image,dtype=np.float64)
            if image.ndim == 3:
                   r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
                   image = 0.2989 * r + 0.5870 * g + 0.1140 * b  # ra ảnh 2D
            final_image = np.zeros((len(image),len(image[0])))
            gx = np.zeros((len(image),len(image[0])))
            gy = np.zeros((len(image),len(image[0])))

            for i in range(1, len(image)-1): # Height
                 for j in range(1, len(image[0]) - 1): # Width
                     gx[i][j] = (image[i - 1][j - 1] + 1*image[i][j - 1] + image[i + 1][j - 1]) - (image[i - 1][j + 1] + 1*image[i][j + 1] + image[i +
1][j + 1])
                     gy[i][j] = (image[i - 1][j - 1] + 1*image[i - 1][j] + image[i - 1][j + 1]) - (image[i + 1][j - 1] + 1*image[i + 1][j] + image[i +
1][j + 1])
                     final_image[i][j] = min(255, np.sqrt(gx[i][j]**2 + gy[i][j]**2))
            return final_image

def robert(image):
            print("PROCESSING: Executing Robert Cross Edge Detection...")
            image = np.array(image,dtype=np.float64)
            if image.ndim == 3:
                   r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
                   image = 0.2989 * r + 0.5870 * g + 0.1140 * b  # ra ảnh 2D
            final_image = np.zeros((len(image),len(image[0])))
            gx = np.zeros((len(image),len(image[0])))
            gy = np.zeros((len(image),len(image[0])))

            for i in range(1, len(image)-1): # Height
               for j in range(1, len(image[0]) - 1): # Width
                gx[i][j] = (image[i - 1][j - 1] - image[i][j])
                gy[i][j] = (-image[i][j] + image[i - 1][j])
                final_image[i][j] = min(255, np.sqrt(gx[i][j]**2 + gy[i][j]**2))

            return final_image


def gaussian_blur(image, sigma=1.4):
        return gaussian_filter(image, sigma)
def sobel_filter(image):
    img_final = np.zeros((len(image),len(image[0])))
    grar_dir = np.zeros((len(image),len(image[0])))
    gx = np.zeros((len(image),len(image[0])))
    gy = np.zeros((len(image),len(image[0])))
    for i in range(1, len(image)-1): # Height
     for j in range(1, len(image[0]) - 1): # Width
          gx[i][j] = (image[i - 1][j - 1] + 2*image[i][j - 1] + image[i + 1][j - 1]) - (image[i - 1][j + 1] + 2*image[i][j + 1] + image[i +
1][j + 1])
          gy[i][j] = (image[i - 1][j - 1] + 2*image[i - 1][j] + image[i - 1][j + 1]) - (image[i + 1][j - 1] + 2*image[i + 1][j] + image[i +
1][j + 1])
          img_final[i][j] = min(255, np.sqrt(gx[i][j]**2 + gy[i][j]**2))
          grar_dir[i][j] =   np.arctan2(gy[i][j], gx[i][j])
    return img_final, grar_dir
def non_max_supression(grad_mag,grar_dir):
    H,W = grad_mag.shape
    Z_img = np.zeros((H,W),dtype = np.float32)
    
    angle = grar_dir * 180 / np.pi
    angle[angle < 0] += 180
    for i in range(1,H-1):
        for j in range(1,W-1):
            q = 255
            r = 255
            # toa do thuoc chieu ngang
            if(0 <= angle[i,j] <= 35.5 or 145 <= angle[i,j] <= 167.5):
                q = grad_mag[i,j-1]
                r = grad_mag[i,j+1]
            #toa do thuoc cheo trai
            elif(32.5 <= angle[i,j] <= 77.5):
                q = grad_mag[i-1,j+1]
                r = grad_mag[i+1,j-1]
            #tao do theo chieu doc
            elif(77.5 <= angle[i,j]<=122.5):
                q = grad_mag[i,j]
                r = grad_mag[i+1,j]
            #toa do theo chieu chap phai
            elif(122.5 <= angle[i,j] <= 167.5):
                q = grad_mag[i-1,j-1]
                r = grad_mag[i+1,j+1]
            if(grad_mag[i,j] >= q) and (grad_mag[i,j] >= r):
                Z_img[i,j] = grad_mag[i,j]
            else:
                Z_img[i,j] = 0
    return Z_img
def threshold(image, low, high):
    strong = 255
    weak = 50
    M, N = image.shape
    res = np.zeros((M,N), dtype=np.int32)

    strong_i,strong_j = np.where(image >= high)
    weak_i,weak_j = np.where((image <= high) & (image >= low))
    res[strong_i,strong_j] = strong
    res[weak_i,weak_j] = weak

    return (res,weak,strong)
def hysteresis(image, weak, strong=255):
    rows, cols = image.shape
    for i in range(1, rows-1):
        for j in range(1, cols-1):
            if image[i, j] == weak:
                # Kiểm tra 8 lân cận
                if ((image[i+1, j-1] == strong) or (image[i+1, j] == strong) or (image[i+1, j+1] == strong)
                    or (image[i, j-1] == strong) or (image[i, j+1] == strong)
                    or (image[i-1, j-1] == strong) or (image[i-1, j] == strong) or (image[i-1, j+1] == strong)):
                    image[i, j] = strong   # Kết nối với cạnh mạnh → giữ lại
                else:
                    image[i, j] = 0         # Không kết nối → loại bỏ
    return image
def canny(image):
    print("PROCESSING: Executing Canny Edge Detection...")
    image = np.array(image,dtype=np.float64)
    if image.ndim == 3:
                   r, g, b = image[:, :, 0], image[:, :, 1], image[:, :, 2]
                   image = 0.2989 * r + 0.5870 * g + 0.1140 * b  # ra ảnh 2D

    img_blur = gaussian_blur(image, sigma=0.8)

    grad_mag, grad_dir = sobel_filter(img_blur)
    non_max_img = non_max_supression(grad_mag, grad_dir)
    thresh_img, weak, strong = threshold(non_max_img, 10, 30)
    img_canny = hysteresis(thresh_img, weak, strong)
    return img_canny