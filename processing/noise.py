from PIL import Image
import matplotlib.pyplot as plt
import numpy as np
from skimage.util import random_noise

def add_salt_pepper(image):
    gray_img = np.array(image)
    sp_img = random_noise(gray_img, mode='s&p',amount=0.03)
    sp_img = (sp_img * 255).astype(np.uint8)
    print("PROCESSING: Adding Salt & Pepper Noise...")
    return sp_img

def add_gaussian(image):
    gray_img = np.array(image)
    gauss_img = random_noise(gray_img, mode='gaussian', mean=0, var=0.02)
    gauss_img = (gauss_img * 255).astype(np.uint8)
    print("PROCESSING: Adding Gaussian Noise...")
    return gauss_img