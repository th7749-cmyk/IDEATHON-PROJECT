import cv2
import numpy as np

def detect_heat_risk(image_path):
    img = cv2.imread(image_path)
    img = cv2.resize(img, (600, 400))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 70, 150)

    edge_pixels = np.count_nonzero(edges)
    total_pixels = img.shape[0] * img.shape[1]
    edge_percent = round((edge_pixels / total_pixels) * 100, 2)

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower_green = np.array([35, 40, 40])
    upper_green = np.array([85, 255, 255])
    green_mask = cv2.inRange(hsv, lower_green, upper_green)
    green_pixels = np.count_nonzero(green_mask)
    green_percent = round((green_pixels / total_pixels) * 100, 2)

    bright_mask = cv2.inRange(gray, 150, 255)
    bright_pixels = np.count_nonzero(bright_mask)
    building_congestion = round((bright_pixels / total_pixels) * 100, 2)

    green_score = (100 - green_percent)
    building_score = building_congestion * 1.8
    if building_score > 100:
        building_score = 100

    uhvi_score = (edge_percent * 0.15) + (green_score * 0.25) + (building_score * 0.60)
    uhvi_score = round(uhvi_score, 2)

    if uhvi_score >= 45:
        risk = "High"
    elif uhvi_score >= 25:
        risk = "Medium"
    else:
        risk = "Low"

    return risk, edge_percent, green_percent, building_congestion, uhvi_score