import cv2
import numpy as np

def enhance_contrast(image):

    image = image.astype(np.uint8)

    return cv2.equalizeHist(
        image
    )


def gaussian_smooth(
    image,
    kernel=5
):

    return cv2.GaussianBlur(
        image,
        (kernel, kernel),
        0
    )


def detect_edges(image):

    return cv2.Canny(
        image,
        50,
        150
    )