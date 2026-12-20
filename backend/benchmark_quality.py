"""Reproduce controlled image-quality checks on the two repository photos."""
from pathlib import Path
from time import perf_counter
from statistics import median

import cv2
import numpy as np

from services.photo_quality import inspect_pair, inspect_photo


def variants_for(image):
    small = cv2.resize(image, (640, 640), interpolation=cv2.INTER_AREA)
    return {
        "original": image,
        "dark": cv2.convertScaleAbs(small, alpha=0.15),
        "bright": cv2.convertScaleAbs(small, alpha=0.15, beta=215),
        "blur": cv2.GaussianBlur(small, (21, 21), 6),
        "thumbnail": cv2.resize(small, (128, 128)),
    }


def main():
    root = Path(__file__).resolve().parents[1]
    images = [cv2.imdecode(np.fromfile(root / "img" / f"{i}.jpg", np.uint8),
                           cv2.IMREAD_COLOR) for i in range(2)]
    for index, image in enumerate(images):
        for label, variant in variants_for(image).items():
            print(index, label, inspect_photo(variant))
    inspect_pair(*images)
    durations = []
    for _ in range(30):
        start = perf_counter()
        inspect_pair(*images)
        durations.append(1000 * (perf_counter() - start))
    print(f"30 pairs, median {median(durations):.2f} ms, excluding I/O and decoding")


if __name__ == "__main__":
    main()
