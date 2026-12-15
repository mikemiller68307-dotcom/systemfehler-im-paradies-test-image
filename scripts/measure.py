#!/usr/bin/env python3
"""
Measure structural properties of the test image "Systemfehler im Paradies".

Usage:
    python scripts/measure.py IMAGE [IMAGE ...] [--out FILE] [--scaling-size 224]

Works on any input resolution. The scaling test is parameterised relative to
the 8000 px master: the crop width is trimmed by 32/8000 of the width and the
crop is shifted horizontally by 16/8000 and 32/8000 of the width (rounded to
whole pixels), then downscaled to --scaling-size x --scaling-size (Lanczos).

Output: JSON (stdout, or --out FILE).
Requires: numpy, Pillow, scipy.
"""
import argparse
import hashlib
import json
import sys

import numpy as np
from PIL import Image
from scipy.signal import find_peaks

# Reference geometry of the master file (used to scale the scaling-test parameters).
REF_SIZE = 8000
REF_TRIM = 32
REF_SHIFTS = (0, 16, 32)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def spectrum_peaks(profile, n_top=8):
    """Local maxima of the magnitude spectrum of a mean-removed 1-D profile."""
    n = len(profile)
    mag = np.abs(np.fft.rfft(profile - profile.mean()))
    pk, _ = find_peaks(mag)
    pk = sorted((int(i) for i in pk), key=lambda i: -mag[i])[:n_top]
    return [
        {"bin": i, "period_px": round(n / i, 2), "magnitude": round(float(mag[i]), 1)}
        for i in pk
    ], mag


def fine_harmonic(mag, dominant_bin, n):
    """Peak nearest to twice the dominant frequency (half the dominant period),
    searched within +/-3 bins."""
    target = 2 * dominant_bin
    lo, hi = max(1, target - 3), min(len(mag) - 1, target + 3)
    i = lo + int(np.argmax(mag[lo:hi + 1]))
    return {"bin": i, "period_px": round(n / i, 2), "magnitude": round(float(mag[i]), 1)}


def entropy_bits(gray_u8):
    hist = np.bincount(gray_u8.ravel(), minlength=256).astype(float)
    p = hist / hist.sum()
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def scaling_test(img, size):
    w, h = img.size
    trim = int(round(REF_TRIM * w / REF_SIZE))
    shifts = [int(round(s * w / REF_SIZE)) for s in REF_SHIFTS]
    crop_w = w - trim
    base = None
    out = {
        "crop_size": [crop_w, h],
        "trim_px": trim,
        "output_size": [size, size],
        "resampling": "Lanczos (Pillow)",
        "shifts": [],
    }
    for s in shifts:
        crop = img.crop((s, 0, s + crop_w, h)).resize((size, size), Image.LANCZOS)
        arr = np.asarray(crop.convert("L"), dtype=float)
        if base is None:
            base = arr
            mad = 0.0
        else:
            mad = float(np.abs(arr - base).mean())
        out["shifts"].append({"shift_px": s, "mean_abs_grey_diff_vs_0": round(mad, 2)})
    return out


def measure(path, scaling_size=224):
    img = Image.open(path)
    rgb = np.asarray(img.convert("RGB")).astype(int)
    gray_u8 = np.asarray(img.convert("L"))
    g = gray_u8.astype(float)
    h, w = g.shape

    col = g.mean(axis=0)  # profile across the vertical stripes
    row = g.mean(axis=1)  # profile along the vertical stripes
    col_peaks, col_mag = spectrum_peaks(col)
    row_peaks, _ = spectrum_peaks(row)
    dom = col_peaks[0]

    return {
        "file": path.split("/")[-1],
        "sha256": sha256(path),
        "format": img.format,
        "mode": img.mode,
        "width": w,
        "height": h,
        "grayscale_check": {
            "r_equals_g": bool(np.array_equal(rgb[:, :, 0], rgb[:, :, 1])),
            "g_equals_b": bool(np.array_equal(rgb[:, :, 1], rgb[:, :, 2])),
            "max_channel_difference": int(
                max(
                    np.abs(rgb[:, :, 0] - rgb[:, :, 1]).max(),
                    np.abs(rgb[:, :, 1] - rgb[:, :, 2]).max(),
                )
            ),
        },
        "vertical_period": {
            "method": "dominant peak of the FFT magnitude spectrum of the column-mean profile",
            "dominant": dom,
            "top_peaks": col_peaks,
            "fine_band_half_period": {
                "method": "column-profile spectrum peak nearest twice the dominant frequency",
                **fine_harmonic(col_mag, dom["bin"], w),
            },
        },
        "horizontal_band_period": {
            "method": "dominant peak of the FFT magnitude spectrum of the row-mean profile",
            "dominant": row_peaks[0],
            "top_peaks": row_peaks,
        },
        "neighbour_difference": {
            "method": "mean absolute difference between neighbouring pixels, 8-bit grey levels",
            "across_stripes_horizontal": round(float(np.abs(np.diff(g, axis=1)).mean()), 2),
            "along_stripes_vertical": round(float(np.abs(np.diff(g, axis=0)).mean()), 2),
        },
        "mirror_error": {
            "method": "mean absolute difference between the image and its mirror, 8-bit grey levels",
            "left_right": round(float(np.abs(g - g[:, ::-1]).mean()), 2),
            "top_bottom": round(float(np.abs(g - g[::-1, :]).mean()), 2),
        },
        "histogram_entropy_bits": round(entropy_bits(gray_u8), 2),
        "scaling_test": scaling_test(img, scaling_size),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", help="write JSON to this file instead of stdout")
    ap.add_argument("--scaling-size", type=int, default=224)
    a = ap.parse_args()
    res = [measure(p, a.scaling_size) for p in a.images]
    if len(res) == 1:
        res = res[0]
    text = json.dumps(res, indent=2)
    if a.out:
        with open(a.out, "w") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    sys.exit(main())
