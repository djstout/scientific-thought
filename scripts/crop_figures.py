#!/usr/bin/env python3
"""Crop the book's figures from the full-resolution page images into artwork/figures/figNN.png.

    python3 scripts/crop_figures.py

The book numbers none of its figures (only the two on p. 381 are labelled Fig. I and Fig. II); they are numbered here
in order. Each box below (pixels of the page image, x0 y0 x1 y1) was found by the ink outside the OCR's words and
checked on the scan; the crop is trimmed to the ink and the paper whitened. Needs the page images (see read_scan.py).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import crops  # noqa: E402

OUT = ROOT / "artwork" / "figures"
# figure number: (PDF page, box)
FIGURES = {
    1: (52, (296, 1912, 848, 2464)),
    2: (53, (376, 1240, 1288, 1520)),
    3: (55, (488, 2080, 1328, 2416)),
    4: (57, (1056, 536, 1592, 832)),
    5: (63, (260, 1270, 1420, 1745)),
    6: (128, (512, 1136, 1424, 1560)),
    7: (129, (1064, 728, 1616, 1200)),
    8: (141, (950, 880, 1640, 1210)),
    9: (212, (240, 1568, 784, 2120)),
    10: (300, (600, 536, 1336, 840)),
    11: (325, (504, 2312, 1248, 2680)),
    12: (330, (256, 832, 776, 1200)),
    13: (331, (440, 488, 1248, 1376)),
    14: (357, (1000, 624, 1560, 1120)),
    15: (386, (672, 2184, 1320, 2280)),
    16: (386, (616, 2560, 1392, 2656)),
    17: (389, (384, 1136, 1328, 1736)),
    18: (404, (1408, 1184, 1768, 1552)),
    19: (436, (680, 832, 1376, 992)),
    20: (436, (672, 1432, 1384, 1584)),
    21: (469, (230, 1520, 1440, 1980)),
    22: (474, (600, 2184, 1480, 2632)),
    23: (484, (624, 750, 1400, 1232)),
    24: (485, (424, 456, 1232, 952)),
    25: (487, (360, 1104, 1352, 1448)),
    26: (488, (544, 776, 1408, 1160)),
}
PAD = 8


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = {int(a) for a in sys.argv[1:]}
    for n, (pdf, (x0, y0, x1, y1)) in FIGURES.items():
        if only and n not in only:
            continue
        page = crops.page_image(pdf)
        region = page.crop((max(0, x0 - PAD), max(0, y0 - PAD), min(page.width, x1 + PAD), min(page.height, y1 + PAD)))
        ink = region.point(lambda v: 255 if v < 150 else 0).getbbox()
        pad = 20
        fig = region.crop((max(0, ink[0] - pad), max(0, ink[1] - pad),
                           min(region.width, ink[2] + pad), min(region.height, ink[3] + pad)))
        fig = fig.point(lambda v: 255 if v > 205 else int(v * 255 / 205))
        fig.convert("RGB").save(OUT / f"fig{n:02d}.png", optimize=True)   # RGB: KOReader shows grayscale as a blank box
        print(f"Fig. {n}: PDF page {pdf}, {fig.width} × {fig.height}")


if __name__ == "__main__":
    main()
