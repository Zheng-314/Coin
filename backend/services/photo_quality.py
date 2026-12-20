"""Heuristics for acquisition quality, independent of the authenticity model."""
import cv2
import numpy as np


def inspect_photo(image):
    height, width = image.shape[:2]
    scale = min(1, 640 / max(height, width))
    small = cv2.resize(image, (max(1, round(width * scale)), max(1, round(height * scale))),
                       interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    # Ignore outer background and focus on the center where the coin should be.
    center = gray[h // 5:h - h // 5, w // 5:w - w // 5]
    light = float(center.mean())
    detail = float(cv2.Laplacian(center, cv2.CV_32F).var())
    issues = []
    if min(height, width) < 224:
        issues.append("分辨率不足，请上传短边至少 224 像素的原图")
    if light < 40:
        issues.append("中心偏暗，请增加柔和的侧光")
    elif light > 220:
        issues.append("中心过亮，请避开反光并降低曝光")
    if detail < 30:
        issues.append("纹理较弱，请对焦币面文字并保持手机稳定")
    return dict(width=width, height=height, brightness=round(light, 1),
                detail=round(detail, 1), issues=issues)


def inspect_pair(front, back):
    return dict(front=inspect_photo(front), back=inspect_photo(back),
                duplicate=bool(np.array_equal(front, back)))
