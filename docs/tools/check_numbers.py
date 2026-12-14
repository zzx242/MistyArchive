# -*- coding: utf-8 -*-
"""数字一致性校验：以源码为准，核对报告与 README 里的数量表述。

用法： python docs/tools/check_numbers.py
"""
import glob
import os
import re
import sys

from docx import Document

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "entry", "src", "main", "ets", "model", "CaseData.ets")
ENGINE = os.path.join(ROOT, "entry", "src", "main", "ets", "logic", "Engine.ets")
README = os.path.join(ROOT, "README.md")


def block(text, start_marker):
    start = text.index(start_marker)
    # 跳过类型注解里的 []，从数组字面量 "["
    start = text.index("= [", start) + 2
    depth = 0
    i = start
    while i < len(text):
        if text[i] == "[":
            depth += 1
        elif text[i] == "]":
            depth -= 1
            if depth == 0:
                return text[start:i]
        i += 1
    return text[start:]


def count_ids(seg, prefix="ev_"):
    if prefix:
        return len(re.findall(r"id: '" + prefix, seg))
    return len(re.findall(r"id: '", seg))


def main():
    src = open(DATA, encoding="utf-8").read()
    eng = open(ENGINE, encoding="utf-8").read()

    scenes = count_ids(block(src, "SCENES: SceneDef[] = ["), "")
    events = count_ids(block(src, "EVENTS: EventDef[] = ["), "ev_")
    clues_seg = block(src, "CLUES: ClueDef[] = [")
    clues = count_ids(clues_seg, "")
    endings = count_ids(block(src, "ENDINGS: EndingDef[] = ["), "")
    suspects = count_ids(block(src, "SUSPECTS: SuspectDef[] = ["), "")
    deductions = count_ids(block(src, "DEDUCTIONS: DeductionDef[] = ["), "d_")
    actions = len(re.findall(r"cost: \d+", block(src, "EVENTS: EventDef[] = [")))

    # 双条件线索：reqFlags 里有两个元素
    double_clues = 0
    for m in re.finditer(r"id: '(cl_[a-z_]+)'([\s\S]*?)(?=id: 'cl_|\Z)", clues_seg):
        flags = re.search(r"reqFlags: \[([^\]]*)\]", m.group(2))
        if flags and len([x for x in flags.group(1).split(",") if x.strip()]) == 2:
            double_clues += 1

    ap = int(re.search(r"INITIAL_AP: number = (\d+)", eng).group(1))

    path = max(glob.glob(os.path.join(ROOT, "docs", "*.docx")), key=os.path.getmtime)
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    for idx, t in enumerate(doc.tables):
        if idx == 8:
            continue
        for r in t.rows:
            for c in r.cells:
                text += "\n" + c.text
    readme = open(README, encoding="utf-8").read()

    expect = {
        "个场景": scenes,
        "个事件点": events,
        "条线索": clues,
        "种结局": endings,
        "个可选行动": actions,
        "条双条件线索": double_clues,
        "条命题": deductions,
    }

    print("源码统计: 场景 %d / 事件 %d / 行动 %d / 线索 %d（双条件 %d）/ 结局 %d / 嫌疑人 %d / 命题 %d / 初始行动点 %d"
          % (scenes, events, actions, clues, double_clues, endings, suspects, deductions, ap))

    ok = True
    for unit, value in expect.items():
        found = re.findall(r"(\d+)\s*" + unit, text)
        nums = sorted(set(int(x) for x in found))
        good = (nums == [value]) if nums else False
        ok = ok and good
        print(("  [PASS] " if good else "  [FAIL] ")
              + "报告里 “X%s” = %d" % (unit, value)
              + ("" if not nums else "（实际出现 %s）" % nums))

    ap_found = sorted(set(int(x) for x in re.findall(r"初始\s*(\d+)\s*点", text)))
    good_ap = ap_found == [ap]
    ok = ok and good_ap
    print(("  [PASS] " if good_ap else "  [FAIL] ") + "报告里“初始 %d 点行动力”" % ap
          + ("" if not ap_found else "（实际 %s）" % ap_found))

    # README 抽查
    for unit, value in (("个场景", scenes), ("个事件点", events), ("条线索", clues)):
        nums = sorted(set(int(x) for x in re.findall(r"(\d+)\s*" + unit, readme)))
        good = nums == [value] if nums else True
        ok = ok and good
        print(("  [PASS] " if good else "  [FAIL] ")
              + "README 里 “X%s” = %d" % (unit, value)
              + ("" if not nums else "（实际 %s）" % nums))

    print("-" * 46)
    print("结论:", "数字全部一致" if ok else "存在不一致，见上面 FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
