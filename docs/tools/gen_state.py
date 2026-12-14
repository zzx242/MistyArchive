# -*- coding: utf-8 -*-
"""生成“案件状态迁移图”（报告图 3.2）。画布刻意做小，保证插入 Word 后字号可读。"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "figures")
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"

BG = (255, 255, 255)
INK = (32, 36, 44)
MUTED = (95, 104, 120)
EDGE = (120, 132, 150)


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def box(d, xy, text, fill, outline, font_size=23):
    d.rounded_rectangle(xy, radius=14, fill=fill, outline=outline, width=2)
    x0, y0, x1, y1 = xy
    bb = d.multiline_textbbox((0, 0), text, font=f(font_size), spacing=5, align="center")
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.multiline_text(((x0 + x1 - w) / 2, (y0 + y1 - h) / 2), text, font=f(font_size),
                     fill=INK, spacing=5, align="center")


def arrow(d, p0, p1, label=None, lx=None, ly=None, color=EDGE):
    d.line([p0, p1], fill=color, width=2)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = 11
    d.polygon([p1,
               (p1[0] - L * math.cos(ang - 0.45), p1[1] - L * math.sin(ang - 0.45)),
               (p1[0] - L * math.cos(ang + 0.45), p1[1] - L * math.sin(ang + 0.45))], fill=color)
    if label:
        x = lx if lx is not None else (p0[0] + p1[0]) / 2
        y = ly if ly is not None else (p0[1] + p1[1]) / 2 - 24
        d.text((x, y), label, font=f(18), fill=MUTED)


def main():
    W, H = 1240, 600
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    box(d, (40, 110, 330, 205), "新案件\nap=10，无 flag / 线索", (240, 244, 252), (130, 150, 200))
    box(d, (470, 110, 770, 205), "探索中\nap>0，可换场景 / 调查", (238, 246, 238), (120, 170, 120))
    box(d, (880, 110, 1200, 205), "行动点耗尽\nap=0，行动被拒绝", (255, 248, 232), (200, 160, 90))
    box(d, (470, 330, 770, 430), "已指认\nendingId 写入，案件结束", (246, 240, 246), (180, 140, 180))
    box(d, (880, 330, 1200, 430), "结局 A / B / C\n证据齐 / 缺证据 / 指错", (252, 240, 240), (200, 130, 130))

    arrow(d, (330, 158), (466, 158), "开始调查", ly=122)
    arrow(d, (770, 158), (876, 158), "ap 归零", ly=122)
    arrow(d, (620, 205), (620, 326), "提交指认", lx=630, ly=255)
    arrow(d, (950, 205), (800, 326), "只能指认", lx=850, ly=255)
    arrow(d, (770, 380), (876, 380), "判定", ly=344)
    arrow(d, (470, 380), (230, 209), "重开：清空存档", lx=225, ly=270)

    # 自环
    d.arc((545, 55, 700, 135), 200, 340, fill=(120, 170, 120), width=2)
    d.polygon([(688, 70), (702, 86), (674, 84)], fill=(120, 170, 120))
    d.text((420, 30), "一次行动：扣点 → 写 flag → 解锁线索 → 落盘", font=f(19), fill=MUTED)

    d.text((40, 500), "说明：迁移由 logic/Engine 纯函数完成，每次成功迁移后 CaseStore 立即落盘；",
           font=f(18), fill=MUTED)
    d.text((40, 530), "应用启动时先读 Preferences 恢复 ap / flags / clues / sceneId。", font=f(18), fill=MUTED)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "state.png")
    img.save(path)
    print("saved", path, img.size)


if __name__ == "__main__":
    main()
