"""Field texture of the "Kraina" style: be/tb.png recoloured into kr/tb.png."""
import os

import cv2
import numpy as np

ROOT = os.environ["VIDEO_ROOT"]
source = cv2.imread(f"{ROOT}/be/tb.png")
if source is None:
    raise SystemExit("be/tb.png is missing: run geo2.py first")
hsv = cv2.cvtColor(source, cv2.COLOR_BGR2HSV).astype("f4")
hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
water = hue > 75
out = np.stack(
    [
        np.where(water, hue - 6, hue * 0.55 + 30),
        np.clip(sat * 1.12, 0, 235),
        np.clip(val * np.where(water, 1.1, 1.02), 0, 255),
    ],
    axis=-1,
)
cv2.imwrite(f"{ROOT}/kr/tb.png", cv2.cvtColor(out.astype("u1"), cv2.COLOR_HSV2BGR))
