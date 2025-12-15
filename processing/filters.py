import numpy as np
from scipy.signal import convolve2d
from scipy.ndimage import median_filter, gaussian_filter

# --------------------------------
# 1. Mean Filter
# --------------------------------
def apply_mean(image, kernel_size=5):
    print("PROCESSING: Applying Mean Filter...")

    # Tạo kernel
    kernel = np.ones((kernel_size, kernel_size), dtype=np.float32)
    kernel /= kernel.size

    # Mặc định chạy luôn 3 kênh màu (RGB)
    channels = []
    for c in range(3):
        ch = convolve2d(image[:, :, c], kernel, mode='same', boundary='symm')
        channels.append(ch)
    
    mean_image = np.stack(channels, axis=2)

    return mean_image.astype(np.uint8)


# --------------------------------
# 2. Median Filter
# --------------------------------
def apply_median(image, kernel_size=5):
    print("PROCESSING: Applying Median Filter...")

    channels = []
    for c in range(3):
        ch = median_filter(image[:, :, c], size=kernel_size, mode='reflect')
        channels.append(ch)
    
    median_image = np.stack(channels, axis=2)

    return median_image.astype(np.uint8)


# --------------------------------
# 3. Gaussian Filter
# --------------------------------
def apply_gaussian(image, kernel_size=5, sigma=1.0):
    print("PROCESSING: Applying Gaussian Filter...")

    channels = []
    for c in range(3):
        ch = gaussian_filter(image[:, :, c], sigma=sigma, mode='reflect')
        channels.append(ch)
    
    gaussian_image = np.stack(channels, axis=2)

    return np.clip(gaussian_image, 0, 255).astype(np.uint8)