# -*- coding: utf-8 -*-
"""生成报告所需的两张示意图（系统架构图、业务流程图）。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "figures")
os.makedirs(OUT, exist_ok=True)

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"

def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

BG = (255, 255, 255)
INK = (32, 36, 44)
MUTED = (95, 104, 120)
ACCENT = (200, 140, 40)
BOX = (245, 247, 250)
EDGE = (120, 132, 150)


def rounded(draw, xy, r=14, fill=BOX, outline=EDGE, width=2):
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def center_text(draw, xy, text, font, fill=INK):
    x0, y0, x1, y1 = xy
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=8, align="center")
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text(((x0 + x1 - w) / 2, (y0 + y1 - h) / 2), text, font=font, fill=fill, spacing=8, align="center")


def arrow(draw, p0, p1, label=None, font=None, color=EDGE):
    draw.line([p0, p1], fill=color, width=2)
    import math
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L, W = 12, 6
    a1 = (p1[0] - L * math.cos(ang - 0.4), p1[1] - L * math.sin(ang - 0.4))
    a2 = (p1[0] - L * math.cos(ang + 0.4), p1[1] - L * math.sin(ang + 0.4))
    draw.polygon([p1, a1, a2], fill=color)
    if label and font:
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        draw.text((mx + 8, my - 26), label, font=font, fill=MUTED)


def architecture():
    W, H = 1680, 1080
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((60, 40), "图 2.1  迷雾档案系统架构", font=f(38, True), fill=INK)
    d.text((60, 96), "ArkTS + ArkUI · Stage 模型 · 单向数据流", font=f(22), fill=MUTED)

    # 表现层
    rounded(d, (60, 160, W - 60, 330), fill=(250, 246, 238), outline=(214, 178, 110))
    d.text((86, 178), "表现层  pages/Index.ets（ArkUI 声明式 UI）", font=f(24, True), fill=(150, 100, 20))
    views = ["首页简报", "场景探索", "事件详情", "线索本", "最终指认", "结局展示"]
    bw = 230
    for i, v in enumerate(views):
        x = 90 + i * (bw + 20)
        rounded(d, (x, 230, x + bw, 300), r=10, fill=(255, 255, 255), outline=(214, 178, 110))
        center_text(d, (x, 230, x + bw, 300), v, f(22))

    # 状态层
    rounded(d, (60, 370, 820, 500), fill=BOX)
    d.text((86, 388), "状态层  store/CaseStore.ets", font=f(24, True), fill=INK)
    center_text(d, (90, 425, 790, 490), "持有 CaseSnapshot（行动点 / flag / 线索 / 场景 / 结局）\n编排一次操作：调用规则引擎 → 立即落盘 → 向外抛最新快照", f(20), MUTED)

    # 持久化
    rounded(d, (880, 370, W - 60, 500), fill=(238, 246, 244), outline=(120, 170, 160))
    d.text((906, 388), "持久化  service/Storage.ets", font=f(24, True), fill=(30, 110, 100))
    center_text(d, (910, 425, W - 90, 490), "SnapshotStorage 接口\nPreferencesStorage（真实设备）/ MemoryStorage（测试）", f(20), MUTED)

    # 逻辑层
    rounded(d, (60, 540, 1020, 740), fill=(240, 244, 252), outline=(130, 150, 200))
    d.text((86, 558), "逻辑层  logic/Engine.ets（纯函数，无副作用）", font=f(24, True), fill=(45, 70, 140))
    items = ["isSceneAvailable\n场景解锁", "isEventVisible\n事件可见性", "applyAction\n行动点与效果", "evaluateClues\n双条件解锁", "resolveEnding\n三结局判定", "serialize\n快照序列化"]
    bw2 = 140
    for i, it in enumerate(items):
        x = 86 + i * (bw2 + 18)
        rounded(d, (x, 605, x + bw2, 720), r=8, fill=(255, 255, 255), outline=(150, 168, 210))
        center_text(d, (x, 605, x + bw2, 720), it, f(18))

    # 数据层
    rounded(d, (1060, 540, W - 60, 740), fill=(246, 240, 246), outline=(180, 140, 180))
    d.text((1086, 558), "数据层  model/CaseData.ets", font=f(24, True), fill=(110, 60, 110))
    center_text(d, (1090, 600, W - 90, 730),
                "3 个场景（SceneDef）\n12 个事件点（EventDef）\n5 条线索（ClueDef，2 条双条件）\n3 种结局（EndingDef）\n3 名嫌疑人（SuspectDef）", f(20), MUTED)

    # 箭头
    arrow(d, (440, 330), (440, 368), "读取 / 操作", f(18))
    arrow(d, (820, 470), (876, 470))
    d.text((826, 440), "落盘 / 读档", font=f(16), fill=MUTED)
    arrow(d, (440, 500), (440, 538), "调用", f(18))
    arrow(d, (730, 540), (730, 425), "返回新快照", f(16))
    arrow(d, (1020, 640), (1056, 640), "查询", f(18))

    # 说明
    d.text((60, 790), "数据流（以「导出监控片段」为例）：", font=f(24, True), fill=INK)
    steps = [
        "1. 玩家在「场景探索」点击事件卡片 → Index 调用 CaseStore.act(ev_cctv, export)",
        "2. CaseStore 调用 Engine.applyAction：校验事件可见性 → 校验行动点 → 扣 2 点 → 写入 flag_cctv",
        "3. Engine.evaluateClues 检查 cl_record 的两个前置（flag_cctv + flag_earphone），满足则加入线索本",
        "4. CaseStore 立即把新快照序列化写入 Preferences，并把快照返回给界面",
        "5. Index 用新快照重新渲染：行动点、证据完整度、线索本、可调查事件同步变化",
    ]
    y = 840
    for s in steps:
        d.text((70, y), s, font=f(21), fill=MUTED)
        y += 44

    img.save(os.path.join(OUT, "arch.png"))


def diamond(d, cx, cy, w, h, text, font):
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    d.polygon(pts, fill=(255, 248, 232), outline=(200, 160, 90))
    center_text(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), text, font)


def flow():
    W, H = 1500, 1290
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((60, 40), "图 3.1  一次调查行动的业务流程", font=f(38, True), fill=INK)
    d.text((60, 96), "绿框为正常路径，红框为异常分支，均返回可读提示", font=f(22), fill=MUTED)

    cx = 620
    boxes = []
    y = 150
    steps = [
        ("玩家点击事件卡片中的行动", 70),
        ("事件属于当前场景且未完成？", 60),
    ]
    # 起始
    rounded(d, (cx - 230, y, cx + 230, y + 60), fill=(238, 244, 252), outline=(130, 150, 200))
    center_text(d, (cx - 230, y, cx + 230, y + 60), "玩家在场景中点击一个可调查事件", f(21))
    arrow(d, (cx, y + 60), (cx, y + 110))

    y2 = y + 110
    diamond(d, cx, y2 + 45, 520, 150, "事件可见？\n（场景 / 前置 flag / 未完成）", f(20))
    arrow(d, (cx, y2 + 120), (cx, y2 + 180), "是", f(18))

    y3 = y2 + 180
    diamond(d, cx, y3 + 45, 480, 150, "行动点 ≥ 本次消耗？", f(20))
    arrow(d, (cx, y3 + 120), (cx, y3 + 180), "是", f(18))

    y4 = y3 + 180
    rounded(d, (cx - 240, y4, cx + 240, y4 + 66), fill=(238, 246, 238), outline=(120, 170, 120))
    center_text(d, (cx - 240, y4, cx + 240, y4 + 66), "扣除行动点，写入本次行动的 flag", f(21))
    arrow(d, (cx, y4 + 66), (cx, y4 + 120))

    y5 = y4 + 120
    diamond(d, cx, y5 + 45, 520, 150, "线索条件全部满足？\n（双条件线索需 2 个前置）", f(20))
    arrow(d, (cx, y5 + 120), (cx, y5 + 180), "是 / 否", f(18))

    y6 = y5 + 180
    rounded(d, (cx - 250, y6, cx + 250, y6 + 66), fill=(238, 246, 238), outline=(120, 170, 120))
    center_text(d, (cx - 250, y6, cx + 250, y6 + 66), "把新快照写入 Preferences 并刷新界面", f(21))
    arrow(d, (cx, y6 + 66), (cx, y6 + 118))

    y7 = y6 + 118
    rounded(d, (cx - 250, y7, cx + 250, y7 + 66), fill=(252, 240, 240), outline=(200, 130, 130))
    center_text(d, (cx - 250, y7, cx + 250, y7 + 66), "界面更新：行动点减少 / 线索入册 / 进度条变化", f(21))

    # 异常分支
    ex = 1180
    rounded(d, (ex - 130, y2 + 20, ex + 230, y2 + 80), fill=(252, 240, 240), outline=(200, 130, 130))
    center_text(d, (ex - 130, y2 + 20, ex + 230, y2 + 80), "提示「事件当前不可调查」", f(19))
    arrow(d, (cx + 260, y2 + 45), (ex - 134, y2 + 50), "否", f(18))

    rounded(d, (ex - 130, y3 + 20, ex + 230, y3 + 80), fill=(252, 240, 240), outline=(200, 130, 130))
    center_text(d, (ex - 130, y3 + 20, ex + 230, y3 + 80), "提示「行动点不足」并拒绝执行", f(19))
    arrow(d, (cx + 240, y3 + 45), (ex - 134, y3 + 50), "否", f(18))

    rounded(d, (ex - 150, y5 + 20, ex + 240, y5 + 80), fill=(252, 240, 240), outline=(200, 130, 130))
    center_text(d, (ex - 150, y5 + 20, ex + 240, y5 + 80), "线索保持锁定，仅记录 flag", f(19))
    arrow(d, (cx + 260, y5 + 45), (ex - 154, y5 + 50), "否", f(18))

    # 结局区
    d.text((70, 1170), "最终指认：指认错人 → 结局 C；指认正确但关键证据不全 → 结局 B；指认正确且两条关键线索齐全 → 结局 A", font=f(21), fill=MUTED)

    img.save(os.path.join(OUT, "flow.png"))


architecture()
flow()
print("done", os.listdir(OUT))
