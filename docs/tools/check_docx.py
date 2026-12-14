# -*- coding: utf-8 -*-
"""报告成品自检：结构、图表、表格行数、遗留占位与过时数字。

用法： python docs/tools/check_docx.py [docx 路径]
"""
import glob
import os
import sys

from docx import Document
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORBIDDEN = ["【填写提示】", "{FIG:", "{CODE}", "None", "nan", "六个视图", "12 条", "5 条线索"]
REQUIRED = ["推理验证", "16 条", "6 条线索", "案件状态迁移图", "Tests run: 16"]


def iter_block_items(doc):
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if not path:
        found = glob.glob(os.path.join(ROOT, "docs", "*.docx"))
        if not found:
            print("没有找到报告 docx")
            return 1
        path = max(found, key=os.path.getmtime)

    doc = Document(path)
    print("报告:", os.path.basename(path), "({:.0f} KB)".format(os.path.getsize(path) / 1024))

    paragraphs = [p.text for p in doc.paragraphs]
    full_text = "\n".join(paragraphs)
    # 表 4.1 是 git 提交记录，历史提交信息里的数字属于当时的真实状态，不参与过时文案检查
    for idx, table in enumerate(doc.tables):
        if idx == 8:
            continue
        for row in table.rows:
            for cell in row.cells:
                full_text += "\n" + cell.text

    ok = True

    def check(label, passed, detail=""):
        nonlocal ok
        ok = ok and passed
        print(("  [PASS] " if passed else "  [FAIL] ") + label + ((" · " + detail) if detail else ""))

    # 1. 结构：一级标题顺序
    headings = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    expect = ["项目概述", "系统架构", "模块设计", "代码实现与贡献", "模块测试", "运行与总结"]
    check("六个一级章节齐全", all(any(e in h for h in headings) for e in expect), " / ".join(headings)[:80])

    # 2. 图表
    figures = len(doc.inline_shapes)
    shots_exist = all(os.path.exists(os.path.join(ROOT, "docs", "figures", f)) for f in ("run1.png", "run2.png"))
    expect_figs = 5 if shots_exist else 3
    check("内嵌图 ≥%d" % expect_figs, figures >= expect_figs, "实际 %d" % figures)
    captions = [p for p in paragraphs if p.strip().startswith("图")]
    check("图题存在", len(captions) >= 3, "图题 %d 个" % len(captions))

    # 3. 表格
    check("表格数量 = 10（模板自带评分表 + 数据表）", len(doc.tables) == 10, "实际 %d" % len(doc.tables))
    t_test = doc.tables[9]
    check("表 5.1 含 16 条用例", len(t_test.rows) == 17, "行数 %d" % len(t_test.rows))
    t_git = doc.tables[8]
    git_text = "\n".join(c.text for r in t_git.rows for c in r.cells)
    check("表 4.1 有提交记录", len(t_git.rows) >= 6, "行数 %d" % len(t_git.rows))
    check("表 4.1 覆盖 feat/test/docs", all(k in git_text for k in ("feat(core)", "test:", "docs")))
    t_info = doc.tables[4]
    env = ""
    for row in t_info.rows:
        if "开发环境" in row.cells[0].text:
            env = row.cells[1].text
    check("表 1.1 填了开发环境", "API 26" in env, env[:40])

    # 3.5 图题必须紧跟在图片后面（图 2.1 / 3.1 / 3.2 三张设计图）
    body = list(doc.element.body.iterchildren())
    drawing_before = {}
    for i, el in enumerate(body):
        if el.tag == qn("w:p") and el.find(".//" + qn("w:drawing")) is not None:
            if i + 1 < len(body):
                drawing_before[i + 1] = True
    bad_caps = []
    for i, el in enumerate(body):
        if el.tag != qn("w:p"):
            continue
        text = "".join(n.text or "" for n in el.iter(qn("w:t")))
        if text.strip().startswith(("图2.1", "图3.1", "图3.2")):
            if not drawing_before.get(i):
                bad_caps.append(text.strip()[:20])
    check("三张设计图的图题紧随图片", len(bad_caps) == 0, "异常：" + "、".join(bad_caps) if bad_caps else "")

    # 4. 遗留占位 / 过时数字
    for bad in FORBIDDEN:
        check("不含 %r" % bad, bad not in full_text)
    placeholders = full_text.count("【运行截图占位")
    check("运行截图已嵌入（占位为 0）" if shots_exist else "运行截图占位 = 2",
          (placeholders == 0) if shots_exist else (placeholders == 2), "实际 %d" % placeholders)

    # 5. 必须出现的新内容
    for good in REQUIRED:
        check("包含 %r" % good, good in full_text)

    # 6. 交付物齐全
    figs = ["arch.png", "flow.png", "state.png"]
    check("三张图源文件都在 docs/figures",
          all(os.path.exists(os.path.join(ROOT, "docs", "figures", f)) for f in figs))

    print("-" * 46)
    print("结论:", "报告自检通过" if ok else "报告存在问题，见上面 FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
