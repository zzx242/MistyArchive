# -*- coding: utf-8 -*-
"""把手机/模拟器截图拼成报告用的图 6.1 / 6.2。

用法：
    python docs/tools/compose_screenshots.py run1 a.png b.png [c.png] [d.png]
    python docs/tools/compose_screenshots.py run2 restore.png

输出到 docs/figures/<名字>.png，随后执行 build_report.py 即可把图插进报告。
"""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTDIR = os.path.join(ROOT, "docs", "figures")
W = 460          # 单张缩放后的宽度
GAP = 28
BG = (255, 255, 255)


def load(path):
    im = Image.open(path).convert("RGB")
    h = int(im.height * W / im.width)
    return im.resize((W, h), Image.LANCZOS)


def main():
    if len(sys.argv) < 3:
        print("用法: python docs/tools/compose_screenshots.py <run1|run2> <图1> <图2> [图3] [图4]")
        return 2
    name = sys.argv[1]
    images = [load(p) for p in sys.argv[2:6]]
    if len(images) == 1:
        canvas = images[0]
    elif len(images) == 2:
        h = max(im.height for im in images)
        canvas = Image.new("RGB", (W * 2 + GAP, h), BG)
        for i, im in enumerate(images):
            canvas.paste(im, (i * (W + GAP), 0))
    else:
        cols, rows = 2, 2
        cell_h = max(im.height for im in images)
        canvas = Image.new("RGB", (W * cols + GAP, cell_h * rows + GAP), BG)
        for i, im in enumerate(images[:4]):
            x = (i % cols) * (W + GAP)
            y = (i // cols) * (cell_h + GAP)
            canvas.paste(im, (x, y))

    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, name + ".png")
    canvas.save(out)
    print("saved", out, canvas.size)
    print("接着执行: python docs/tools/build_report.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
