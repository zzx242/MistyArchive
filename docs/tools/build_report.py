# -*- coding: utf-8 -*-
"""按学院模板生成期末大作业个人报告。"""
import os
import sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTDIR = os.path.join(ROOT, "docs")
FIG = os.path.join(OUTDIR, "figures")
TEMPLATE = os.environ.get(
    "REPORT_TEMPLATE",
    r"C:\Users\zzx\Downloads\鸿蒙高级应用开发工程师认证_期末大作业个人报告模板.docx")
OUT = os.path.join(OUTDIR, "鸿蒙高级应用开发工程师认证-20230313132-周子轩-期末大作业报告.docx")

BODY_FONT = "宋体"
CODE_FONT = "Consolas"


def set_run_font(run, name=BODY_FONT, size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)


def body_paragraph(anchor, text, indent=True, first=False):
    p = insert_paragraph_after(anchor, "")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, 12)
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if indent:
        pf.first_line_indent = Pt(24)
    return p


def insert_paragraph_after(paragraph, text="", style=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    np = Paragraph(new_p, paragraph._parent)
    if text:
        np.add_run(text)
    if style:
        np.style = style
    return np


def shade(paragraph, hexcolor="F2F3F5"):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    ppr.append(shd)


def add_code_block(anchor, lines):
    last = anchor
    for i, line in enumerate(lines):
        p = insert_paragraph_after(last, "")
        run = p.add_run(line if line else " ")
        set_run_font(run, CODE_FONT, 8.5)
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Cm(0.6)
        shade(p, "F4F5F7")
        last = p
    return last


def add_picture_after(anchor, path, width_cm=15.5):
    p = insert_paragraph_after(anchor, "")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    return p


def set_cell(cell, text, bold=False, size=10.5, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, size, bold)


def fill_table(table, rows, widths=None):
    """rows 包含表头行；不足则加行，多余则忽略。"""
    while len(table.rows) < len(rows):
        table.add_row()
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            if c < len(table.columns):
                set_cell(table.rows[r].cells[c], val, bold=(r == 0))
    if widths:
        for i, w in enumerate(widths):
            if i < len(table.columns):
                for row in table.rows:
                    row.cells[i].width = Cm(w)


GITHUB_CFG = os.path.join(ROOT, "docs", "github.json")
_gh_user = os.environ.get("GITHUB_USER", "")
_gh_url = os.environ.get("GITHUB_REPO_URL", "")
if (not _gh_user or not _gh_url) and os.path.exists(GITHUB_CFG):
    import json as _json
    try:
        _cfg = _json.load(open(GITHUB_CFG, encoding="utf-8"))
        _gh_user = _gh_user or _cfg.get("user", "")
        _gh_url = _gh_url or _cfg.get("repo_url", "")
    except Exception:
        pass
GITHUB_USER_VALUE = _gh_user or "待注册后填写（提交前补齐）"
GITHUB_URL_VALUE = _gh_url or "待注册后填写（提交前补齐）"

doc = Document(TEMPLATE)

# ---------- 封面 ----------
for p in doc.paragraphs[:30]:
    t = p.text.strip()
    if t.startswith("班") and "级" in t:
        for r in p.runs:
            r.text = ""
        p.runs[0].text = "班    级：         23 物联 1 班"
    elif t.startswith("学生姓名"):
        for child in list(p._p):
            if child.tag != qn("w:pPr"):
                p._p.remove(child)
        r = p.add_run("学生姓名：            周子轩")
        set_run_font(r, BODY_FONT, 16)
    elif t.startswith("学") and "号" in t:
        for child in list(p._p):
            if child.tag != qn("w:pPr"):
                p._p.remove(child)
        r = p.add_run("学    号：            20230313132")
        set_run_font(r, BODY_FONT, 16)
    elif t.startswith("成") and "绩" in t:
        p.add_run(" ")

# ---------- 表格 ----------
t_info = doc.tables[4]
fill_table(t_info, [
    ["项目要素", "填写内容"],
    ["作品名称", "迷雾档案 · 校园线索推理"],
    ["指定主题", "主题一《迷雾档案》校园线索推理与多结局探索 App"],
    ["姓名（学号）", "周子轩（20230313132）"],
    ["GitHub 账号", GITHUB_USER_VALUE],
    ["GitHub 仓库链接", GITHUB_URL_VALUE],
    ["小组成员", "无（独立完成）"],
    ["开发环境", "DevEco Studio 26.0.1 Release（build 261.23567.138.36.2601450）；HarmonyOS SDK API 26（26.0.1）；hvigor 6.26.22；ohpm 26.0.1.220；Git 2.56.1；compatible/targetSdkVersion 5.0.0(12)（模拟器为 HarmonyOS 5.0.1 / API 17）"],
], widths=[4.0, 11.5])

t_mod = doc.tables[5]
fill_table(t_mod, [
    ["模块名称", "主要职责", "输入/输出", "负责人"],
    ["表现层 pages/Index.ets", "七个视图的声明式渲染、用户操作转发、顶栏状态展示", "用户点击 → 调用 CaseStore → 新快照", "周子轩"],
    ["状态层 store/CaseStore.ets", "持有当前快照、编排一次操作、操作后立即落盘", "操作请求 → 最新快照 / 可读错误提示", "周子轩"],
    ["逻辑层 logic/Engine.ets", "场景解锁、事件可见性、行动点结算、线索解锁、结局判定、序列化", "快照 + 事件/行动 → 新快照或 CaseError", "周子轩"],
    ["数据层 model/CaseData.ets", "3 个场景、12 个事件点、6 条线索、3 种结局、3 名嫌疑人的静态定义", "查询 id → 定义对象", "周子轩"],
    ["持久化 service/Storage.ets", "SnapshotStorage 接口、Preferences 实现、内存 Mock 实现", "快照 JSON → 本地文件", "周子轩"],
], widths=[5.0, 6.2, 4.6, 2.0])

t_data = doc.tables[6]
fill_table(t_data, [
    ["类/数据对象", "关键字段与类型", "业务含义", "存储与读取方式"],
    ["CaseSnapshot", "ap:number；flags:string[]；clues:string[]；doneEvents:string[]；sceneId:string；endingId:string；suspectId:string", "一局推理的完整状态", "Preferences 单键 JSON，每次行动后覆盖写入"],
    ["EventDef", "id；sceneId；title；text；once:boolean；reqFlags:string[]；reqClues:string[]；actions:ActionDef[]", "一个可调查事件点及其可选行动", "代码内静态常量，随包发布"],
    ["ClueDef", "id；title；text；reqFlags:string[]；reqClues:string[]；key:boolean", "线索文本与解锁条件（key 标记关键线索）", "代码内静态常量"],
    ["ActionDef / Effect", "id；label；cost:number；narrative；effect.addFlags/addClues/unlockScene", "事件下的具体行动与它产生的状态变化", "随 EventDef 静态定义"],
], widths=[2.8, 7.6, 4.2, 3.6])

t_api = doc.tables[7]
fill_table(t_api, [
    ["接口/方法", "输入参数", "返回值", "异常/边界处理"],
    ["isEventVisible(event, snap)", "EventDef、CaseSnapshot", "boolean", "场景不符、一次性事件已完成、前置不足均返回 false"],
    ["applyAction(snap, eventId, actionId)", "CaseSnapshot、string、string", "CaseSnapshot（新对象）", "抛 CaseError：EVENT_NOT_FOUND / EVENT_LOCKED / ACTION_NOT_FOUND / NO_AP / CASE_FINISHED"],
    ["evaluateClues(snap)", "CaseSnapshot", "CaseSnapshot", "条件不全的线索保持锁定，已解锁不重复添加"],
    ["resolveEnding(snap, suspectId)", "CaseSnapshot、string", "结局 id（ed_true / ed_silent / ed_wrong）", "未知嫌疑人按“指认错误”处理，不会崩溃"],
    ["CaseStore.act / restore / reset", "eventId、actionId / 无 / 无", "Promise<boolean>", "存储失败只记录提示，不阻断界面；存档损坏回退新案件"],
], widths=[4.6, 4.4, 3.6, 5.2])

def git_commits(limit=20):
    import subprocess
    import shutil
    git = os.environ.get("GIT_EXE") or shutil.which("git") or r"D:\HarmonyOS\Git\cmd\git.exe"
    out = subprocess.check_output([git, "-c", "core.quotepath=false", "log",
                                   "--pretty=%h|%s", "--name-only"],
                                  cwd=ROOT).decode("utf-8", "replace")
    commits = []
    cur = None
    for line in out.splitlines():
        if not line.strip():
            continue
        if "|" in line:
            parts = line.split("|", 1)
            cur = [parts[0], parts[1], []]
            commits.append(cur)
        elif cur is not None:
            cur[2].append(line.strip())
    commits.reverse()
    code_rows = []
    docs_count = 0
    for h, msg, files in commits:
        if msg.startswith("docs:") or (msg.startswith("chore:") and "骨架" not in msg):
            docs_count += 1
            continue
        shown = "、".join(os.path.basename(f) for f in files[:2]) if files else "-"
        code_rows.append([h, msg, shown])
    rows = [["Commit 短哈希", "提交说明", "涉及文件/功能"]]
    rows.extend(code_rows[-limit:])
    if docs_count > 0:
        rows.append(["—", "docs/chore: 文档、图表与工程脚本（多次提交）", "docs/、README.md"])
    return rows


t_git = doc.tables[8]
fill_table(t_git, git_commits(), widths=[3.0, 7.6, 6.4])

t_test = doc.tables[9]
fill_table(t_test, [
    ["序号 / 类型", "Mock 输入 / 前置条件", "预期结果", "实际结果"],
    ["1 正常", "flags=[flag_accesslog, flag_duty]", "cl_access 进入线索本", "Pass，clues.length=1"],
    ["2 边界", "只有 flag_accesslog", "cl_access 保持锁定", "Pass，clues.length=0"],
    ["3 边界", "ap=1，行动消耗 1", "允许执行，ap 归零", "Pass，ap=0 且 flag 写入"],
    ["4 异常", "ap=1，导出监控消耗 2", "抛 NO_AP，ap 不被扣成负数", "Pass，ap 仍为 1"],
    ["5 异常", "同一一次性事件重复触发", "抛 EVENT_LOCKED", "Pass"],
    ["6 异常", "钟楼缺少 flag_warned / cl_earphone", "抛 SCENE_LOCKED", "Pass"],
    ["7 正常", "监控事件在无 flag / 有 flag 两种状态", "不可见 → 可见", "Pass"],
    ["8 正常", "指认错误的人 / 缺证据 / 证据齐全", "ed_wrong / ed_silent / ed_true", "Pass，三条分支均正确"],
    ["9 正常", "序列化后反序列化", "ap、flags、clues、sceneId 完全一致", "Pass"],
    ["10 异常", "版本号不符 / 非 JSON 文本", "抛 SNAPSHOT_VERSION / SNAPSHOT_BROKEN", "Pass"],
    ["11 Mock", "注入 MockStorage 后 act 一次并重建 CaseStore", "落盘 1 次、重启恢复、reset 清空", "Pass"],
    ["12 正常", "从开局连续执行 5 个行动后指认", "结局 ed_true", "Pass"],
    ["13 正常", "clues=[cl_record] 时验证命题 d_two", "命题成立，缺失列表为空", "Pass，provenCount=1"],
    ["14 异常", "d_locker 只满足一条 / 命题 id 不存在", "不成立并列出缺失；抛 DEDUCTION_NOT_FOUND", "Pass"],
    ["15 正常", "老周事件连续问两次（push + ask）", "flag_warned 与 flag_labkey 都写入，不报错", "Pass"],
    ["16 正常", "按通关路线连续执行 8 点行动力", "ap=2，两条关键线索齐，结局 ed_true", "Pass"],
], widths=[2.8, 5.6, 4.8, 4.6])

# ---------- 正文占位替换 ----------
CONTENTS_ALL = [
    # 1.2 项目简介
    [
        "《迷雾档案》是一款面向校园推理爱好者的单机悬疑推理应用。玩家扮演深夜留校的调查者，在旧图书馆、实验楼三层、钟楼天台三个场景中调查 12 个事件点，通过比对借阅登记册、门禁日志、监控片段、通风管道留言和天台录音，还原物理系学生林晓在 23:52 失踪的经过，并在最后指认真正的当事人。",
        "应用把“调查—取证—推理—指认”做成一条完整、可重玩的流程：每做一个行动消耗 1—2 点行动力，线索解锁严格依赖前置条件，其中两条关键线索各有 2 个前置条件、缺一不可；行动点耗尽后只能提交指认，证据完整度不同会走向三种不同结局。所有进度实时写入本地，退出应用再进入可以接着推理。",
    ],
    # 1.3 需求完成情况
    [
        "按照选题要求逐项核对，各项功能的完成情况如下：",
        "（1）三场景探索：旧图书馆、实验楼三层、钟楼天台全部实现，场景按前置条件解锁，进入场景后只展示当前场景的可调查事件，已完成的一次性事件自动隐藏。",
        "（2）12 个可交互事件点：共实现 12 个事件、14 个可选行动，每个行动都有独立文案与状态效果，行动消耗 0—2 点行动力。",
        "（3）3 条双条件线索：门禁刷卡记录依赖“门禁日志 + 值班表”，午夜录音依赖“监控片段 + 耳机里的书页”，教师卡借用登记依赖“教师卡线索 + 登记册签名”；三条线索都做了“只满足一条时不成立”的边界测试。",
        "（4）线索与选择真实改变后续：耳机里的书页同时是钟楼场景的解锁条件之一，值班表只有进入钟楼后才能拿到，因此两条关键线索必须跨场景收集。",
        "（5）三种结局：指认错人、指认正确但证据不全、证据齐全分别对应结局 C/B/A，判定逻辑集中在 resolveEnding 一个纯函数中。",
        "（6）数据持久化与恢复：每完成一个行动立即写入 Preferences，杀进程重进可以恢复行动点、线索、场景和已完成事件；存档损坏或版本不符时自动回退新案件，不会崩溃。",
        "（7）推理验证：新增“推理验证”页，把 3 条命题与线索绑定，条件不足时列出还缺哪条线索，形成“调查→搜集线索→验证推理条件→作出最终判断→进入对应结局”的完整链条。",
        "（8）单元测试：本地单元测试 16 条，覆盖正常、边界、异常三类输入，并用 MockStorage 替代 Preferences，`Tests run: 12, Failure: 0, Error: 0, Pass: 12`。",
    ],
    # 2.1 整体架构
    [
        "应用采用 Stage 模型下的分层结构，自上而下分为表现层、状态层、逻辑层、数据层，持久化能力通过接口单独抽离，整体是一条单向数据流：界面不直接修改状态，而是把用户操作交给状态层，状态层调用纯函数规则引擎得到新快照，落盘后再把快照交回界面渲染。",
        "这样拆分的好处是：所有业务规则（场景解锁、行动点结算、双条件线索、结局判定）都集中在 logic/Engine.ets 中，既不依赖 ArkUI 组件，也不依赖设备能力，因此可以脱离界面直接做单元测试；界面只负责“把快照画出来”和“把点击转发出去”。",
        "{FIG:arch}",
        "以“导出 23:50—00:10 监控片段”为例说明数据在各模块间的传递：",
        "① 玩家在场景探索页点击事件卡片，Index 调用 CaseStore.act('ev_cctv', 'export')；",
        "② CaseStore 调用 Engine.applyAction，先校验事件可见性（场景为实验楼、前置 flag_accesslog 已获得），再校验行动点是否够 2 点；",
        "③ 校验通过后扣 2 点行动力、写入 flag_cctv，并调用 evaluateClues 检查午夜录音的两个前置（flag_cctv + flag_earphone）；",
        "④ CaseStore 立刻把新快照序列化写入 Preferences，然后把快照返回给 Index；",
        "⑤ Index 用新快照重新渲染：行动点从 7 变成 5，线索本新增“午夜录音”，顶栏证据完整度上升。",
    ],
    # 2.2 模块划分
    [
        "五个模块之间的接口都用 ArkTS 的 interface / class 明确声明，模块表见表 2.1。以一次完整的“实验室取证”为例：玩家先在图书馆拿到 flag_lab_access，表现层把场景切换请求交给状态层，状态层调用 switchScene 校验实验楼是否解锁；进入实验楼后，监控事件只有在门禁日志被导出后才可见，因此“门禁读卡器 → 走廊监控 → 通风管道”三个事件形成了一条链，任何一环没有完成，后面的模块都不会放行。",
        "模块之间只通过 CaseSnapshot 传递状态，不共享可变对象：Engine 的每个函数都返回新快照，CaseStore 持有并替换快照，界面拿到的是只读快照。这样既避免了多视图之间的状态不一致，也让“操作失败不改变任何状态”成为默认行为。",
    ],
    # 2.3 本人职责
    [
        "本作品为独立完成，五个模块的设计与编码均由本人承担：从选题、需求拆解、数据结构设计，到规则引擎、持久化、界面与测试，全部独立实现。",
        "开发过程中做出的关键设计决定有三个：第一，把业务规则从界面里抽出来做成纯函数，保证规则可以被 16 条单元测试直接验证；第二，状态采用“不可变快照 + 整体替换”的方式，而不是在界面上散落多个 @State，避免状态不同步；第三，持久化只暴露 SnapshotStorage 接口，真实环境用 Preferences、测试环境用 MockStorage，使存档逻辑可以脱离设备运行。",
        "这些决定让应用在只有命令行环境时也能验证核心逻辑：`hvigorw test` 在 PC 上直接执行 16 条用例，不需要模拟器或真机，这为后续界面联调节省了大量时间。",
    ],
    # 3.1 功能设计
    [
        "以“一次调查行动”为主线，功能流程如图 3.1 所示。玩家在场景中点击事件卡片后，应用先判断事件是否可见（是否属于当前场景、是否已经完成、前置 flag 与线索是否满足），再判断行动点是否足够，两个条件同时满足才扣除行动点并写入本次行动的 flag；随后检查线索的解锁条件，条件齐全的线索进入线索本，最后统一落盘并刷新界面。",
        "{FIG:flow}",
        "流程中有三处重要的状态变化：第一，行动点只会减少、不会增加，初始 10 点，归零后所有行动都会被拒绝，界面提示玩家进入最终指认；第二，一次性事件完成后会写入 doneEvents，再次进入场景时该事件不再出现，避免重复刷取线索；第三，线索的解锁不是“拿到 flag 就解锁”，而是每次行动后重新计算全部线索的条件，因此跨场景收集到的两个 flag 可以在最后一次行动时同时生效。",
        "边界情况主要有两类：一是行动点刚好等于消耗（例如剩 1 点执行消耗 1 点的行动），此时允许执行并归零；二是条件只满足一半（例如只拿到门禁日志、没有值班表），此时线索必须保持锁定，界面显示“未解锁 · 需要 2 个前置条件同时满足”。这两类情况都写进了单元测试。",
    ],
    # 3.2 数据设计
    [
        "数据分为“静态定义”和“运行状态”两类。静态定义（场景、事件、线索、结局、嫌疑人）以常量数组的形式写在 model/CaseData.ets 中，随应用一起打包，不需要网络；运行状态只有 CaseSnapshot 一个对象，包含行动点、已获得 flag、已解锁线索、已完成事件、当前场景、结局与指认对象。",
        "运行状态在持久化时被序列化为一段 JSON，写入 Preferences 的 case_snapshot 键，并带一个 version 字段。读取时先校验版本号，再逐字段检查合法性（行动点必须是非负数字、场景 id 必须存在、结局 id 必须合法），任何一项不通过就抛出 CaseError，由 CaseStore 捕获后清空存档、回退到新案件。这样即使玩家在写入过程中强杀进程导致半截 JSON，应用也不会闪退。",
    ],
    # 3.3 接口设计
    [
        "核心接口见表 3.2。applyAction 是最关键的一个：它在一次调用里完成“可见性校验 → 行动点校验 → 扣点 → 写 flag → 记完成 → 解锁线索”六件事，并把所有失败情况统一成 CaseError，界面只需要读取 message 展示即可，不需要写 if-else 判断错误类型。",
        "存储接口被设计成 Promise 形式，load / save / clear 三个方法都不返回业务数据，只负责把字符串读出来或写进去。这样界面层完全感知不到 Preferences 的存在，测试时换成 MockStorage 即可验证“写一次、重建仓库后能读回、reset 后清空”的完整链路。",
    ],
    # 4.1 核心代码
    [
        "下面这段代码是规则引擎的核心（entry/src/main/ets/logic/Engine.ets 中的 applyAction 方法），它解决的是“把一次玩家操作安全地转换成新状态”的问题：",
        "{CODE}",
        "这段实现有几个关键点：第一，所有前置校验都在修改状态之前完成，任何一步失败都直接 throw，因此调用方拿到的快照要么完整生效、要么完全没变；第二，一次性事件的判重放在 isEventVisible 里，重复触发会得到 EVENT_LOCKED 而不是静默重复加分；第三，写 flag 时做了去重，配合 evaluateClues 的“已解锁不重复添加”，保证多次行动不会让线索数量膨胀。",
    ],
    # 4.2 技术应用
    [
        "界面使用 ArkUI 的声明式语法：Column / Row / Scroll / ForEach / Progress 组合出七个视图，视图切换由一个 @State view 字符串驱动，避免了多页面路由之间的状态传递问题；顶栏的行动点、证据完整度、线索数量都直接由快照计算得出，不做额外的中间状态。",
        "状态管理采用“@State + 不可变快照”的方式：CaseStore 每次操作返回新的 CaseSnapshot 实例，界面把它赋给 @State 变量即可触发刷新。相比在组件里散落多个 @State，这种方式让“界面显示的一定是最后一次成功落盘的状态”，调试时只需要看一个对象。",
        "持久化使用 @kit.ArkData 的 Preferences：应用启动时在 EntryAbility 中注入 PreferencesStorage，之后每次成功操作都 put + flush 一次。选择 Preferences 而不是关系型数据库，是因为本作品的状态只有一个 JSON 对象、读写频率低、对事务没有要求，Preferences 的键值模型足够且代码量更小。",
        "构建与测试使用 hvigor 6.26.22：assembleHap 产出未签名 HAP，test 任务在 PC 上直接跑本地单元测试并生成覆盖率报告，两个命令都可以在命令行完成，便于在没有图形界面的环境里做回归。",
    ],
    # 4.3 Git 提交记录
    [
        "个人贡献以 GitHub 实际代码变更及提交记录为准，本仓库的 6 次提交见表 4.1，按“骨架 → 规则 → 持久化 → 界面 → 测试 → 文档”的顺序推进，每次提交都可单独回滚。",
    ],
    # 5.1 Mock 测试设计
    [
        "测试围绕“玩家的一次操作会怎样改变状态”展开，覆盖三类输入：正常路径验证规则生效，边界路径验证临界值不被误判，异常路径验证非法操作被拒绝且不破坏状态。为了验证存档逻辑又不依赖真机，测试里实现了一个 MockStorage：它用一个字符串字段模拟本地文件，同时记录 save 被调用的次数和 clear 是否发生。",
        "具体选择这三类输入的理由是：双条件线索是本作品最容易写错的地方（少一个条件就解锁、或者两个条件都满足却不解锁），所以正常与边界各写一条；行动点是唯一的“资源”，一旦被扣成负数或者扣错，整个玩法就崩了，所以边界（刚好够）与异常（不够）各写一条；一次性事件重复触发、未解锁场景进入这两类错误在界面上不一定看得出来，但在数据层会造成状态污染，因此单独覆盖。",
        "16 条用例中有 1 条是 Mock 测试（第 11 条）：注入 MockStorage 后执行一次行动，断言 save 被调用 1 次；再用同一个存储重建 CaseStore 并 restore，断言 flag_earphone 与行动点都被正确恢复；最后 reset，断言 clear 被调用。这条用例同时验证了“写入—恢复—清空”的完整链路。",
    ],
    # 5.2 测试结果
    [
        "执行命令为 `hvigorw --mode module -p module=entry@default -p product=default test --no-daemon`，最近一次执行结果为 Tests run: 16, Failure: 0, Error: 0, Pass: 16, Ignore: 0，逐条结果见表 5.1。原始输出保存在 entry/.test/default/intermediates/test/coverage_data/test_result.txt，覆盖率报告为 entry/.test/default/outputs/test/reports/index.html。",
        "从结果看，规则引擎的核心分支全部被命中：双条件线索的“满足 / 只满足一半”、行动点的“刚好够 / 不够”、一次性事件的“首次 / 重复”、结局的“错人 / 缺证据 / 证据齐全”都得到了预期结果。异常用例不仅断言了错误码，还断言了失败后快照没有被修改，避免出现“报错了但状态已经脏了”的隐患。",
    ],
    # 5.3 问题与修复
    [
        "问题一：工程刚建好时编译报错“main_pages.json file format is invalid”。排查发现页面清单文件是用 PowerShell 写出的，带了 UTF-8 BOM，资源编译器不认这个 BOM。修复方式是用 UTF8Encoding(false) 重新写入该文件，同时把 AppScope/app.json5、build-profile.json5 一起处理，重新构建后通过。这个问题说明鸿蒙的资源与配置文件对编码前缀敏感，生成脚本要统一使用无 BOM 的 UTF-8。",
        "问题二：第一次跑单元测试时，第 4 条用例期望抛出 NO_AP，实际得到的却是 EVENT_LOCKED。定位后发现是测试数据构造得不完整：applyAction 先校验事件可见性、再校验行动点，而用例只设置了场景和行动点、没有给监控事件所需的 flag_accesslog，所以根本走不到扣点那一步。修复方式是在用例里补上前置 flag，让测试真正落在“行动点不足”这个分支上。这件事也反过来验证了校验顺序是合理的：非法事件不应该因为行动点计算而暴露内部细节。",        "问题三：在 DevEco 模拟器（HarmonyOS 5.0.1 / API 17）上首次运行时，界面暴露出三处问题：Scroll 的内容被垂直居中，顶部出现大片空白；底栏的“推理验证”“重开”两个按钮文字被截断成省略号；进入线索本、推理页后底栏没有回到“探索”的入口，只能重开应用。修复方式分别是：给 Scroll 加 align(Alignment.TopStart)；底栏改成 探索 / 线索本 / 推理 / 指认 / 重开 五个紧凑按钮并设置 padding(0)；给底栏补上“探索”按钮。重新构建安装后在同一台模拟器上截图确认，三处问题都已消失。",

    ],
    # 6.1 运行效果
    [
        "运行后首先进入首页简报，页面用一段文字交代案件背景与玩法规则，底部固定“线索本 / 最终指认 / 重开”三个入口，顶部实时显示行动点与证据完整度。点击“开始调查”进入场景探索，未解锁的场景不会出现在场景切换栏里。",
        "一次典型操作是：在旧图书馆调查“翻开的借阅登记册”，选择“仔细比对笔迹”，行动点从 10 减到 9，线索本里出现“借阅登记册”；随后调查桌角耳机、与老周对话并选择“追问登记册上的签名”，钟楼场景随之解锁；进入实验楼导出监控片段后，午夜录音因为两个前置条件同时满足而进入线索本；最后在天台拍到值班表，门禁刷卡记录同时解锁，两条关键线索齐备。",
        "提交指认时选择周老师，进入结局 A“迷雾散去”；如果只拿到一条关键线索，则进入结局 B“沉默的证词”；如果指认陈默，则进入结局 C“错误的指认”。图 6.1 是在 DevEco 模拟器上实际运行截取的四张界面：场景探索（实验楼）、线索本、推理验证与结局 A。",
        "{FIG:run1}",
    ],
    # 6.2 数据恢复与集成
    [
        "以“行动点与线索”这组数据为例：玩家每完成一次调查，CaseStore 都会把包含 ap、flags、clues、doneEvents 的快照序列化后写入 Preferences。写入发生在界面刷新之前，因此只要界面显示出“行动点已扣”，就一定已经落盘。",
        "验证过程：在 DevEco 模拟器（HarmonyOS 5.0.1 / API 17）上按通关路线调查到钟楼、剩余行动点 2 之后，用 adb 等价的 aa force-stop 杀掉应用进程，再重新启动。应用回到钟楼场景并提示“已恢复上次的推理进度”，行动点 2/10、证据完整度 67%、三张场景标签、已完成事件与退出前完全一致（图 6.2 为杀进程前与重启后的对照）。",
        "{FIG:run2}",
    ],
    # 6.3 个人总结
    [
        "这次大作业我独立完成了从需求拆解到交付的全过程，最大的收获不是写了多少行 ArkUI，而是学会了把“业务规则”和“界面”分开。最开始我把线索判断写在按钮的 onClick 里，改一个条件要翻三个文件；后来把规则抽成纯函数，界面只负责转发操作，16 条单元测试可以在命令行里几秒钟跑完，改规则时心里有底得多。",
        "围绕“状态应该放在哪里”这个疑问，我查阅了两份资料：一份是华为开发者文档《ArkTS 状态管理概述》（https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/arkts-state-management-overview，访问于 2026-12-14），它说明 @State 适合组件内部状态、跨组件共享应使用 AppStorage 或状态管理 V2；另一份是《@ohos.data.preferences 数据持久化》（https://developer.huawei.com/consumer/cn/doc/harmonyos-references/js-apis-data-preferences，访问于 2026-12-14），它明确了 Preferences 适合轻量键值数据、单条 value 有长度上限、写入需要 flush 才落盘。结合两份资料，我选择了“单例 CaseStore + 不可变快照 + Preferences 单键 JSON”的方案。它的局限也很清楚：Preferences 不适合大量结构化数据，本项目只有一局状态所以够用；如果要做多存档、多周目统计，就应该换成关系型数据库 RDB。",
        "从版本上看，我使用的是 DevEco Studio 26.0.1 / API 26（版本说明见 https://developer.huawei.com/consumer/cn/doc/doccenter-release-notes/overview-2600，访问于 2026-12-14）。这一版把常用能力收敛到 @kit.* 命名空间下（如 @kit.ArkData、@kit.AbilityKit），旧版分散的 @ohos.* 导入方式仍可用但已不推荐，迁移时要注意。",
        "下一步我准备做两件具体的事：一是把单页面的视图状态机改成 Navigation + NavPathStack，学习官方的路由与转场能力；二是引入 RDB，把线索、事件、结局拆成表，为“多周目存档 + 结局收集”做准备。资料核查方法是：先在开发者文档里确认 API 的起始版本与废弃说明，再在 DevEco 里用最小工程验证一遍编译与运行，最后对照 release notes 确认该能力在当前 SDK 上的行为。",
    ],
]

CODE_LINES = [
    "export function applyAction(snap: CaseSnapshot, eventId: string,",
    "    actionId: string): CaseSnapshot {",
    "  if (snap.isFinished()) {",
    "    throw new CaseError('CASE_FINISHED', '案件已经结束');",
    "  }",
    "  const event = findEvent(eventId);",
    "  if (event === undefined) {",
    "    throw new CaseError('EVENT_NOT_FOUND', '事件不存在：' + eventId);",
    "  }",
    "  if (!isEventVisible(event, snap)) {",
    "    throw new CaseError('EVENT_LOCKED', '事件当前不可调查：' + event.title);",
    "  }",
    "  let action: ActionDef | undefined = undefined;",
    "  for (let i = 0; i < event.actions.length; i++) {",
    "    if (event.actions[i].id === actionId) { action = event.actions[i]; break; }",
    "  }",
    "  if (action === undefined) {",
    "    throw new CaseError('ACTION_NOT_FOUND', '行动不存在：' + actionId);",
    "  }",
    "  if (action.cost > snap.ap) {",
    "    throw new CaseError('NO_AP', '行动点不足，剩余 ' + snap.ap + ' 点');",
    "  }",
    "  const next = snap.clone();",
    "  next.ap = next.ap - action.cost;",
    "  for (let i = 0; i < action.effect.addFlags.length; i++) {",
    "    const flag: string = action.effect.addFlags[i];",
    "    if (next.flags.indexOf(flag) < 0) { next.flags.push(flag); }",
    "  }",
    "  if (event.once && next.doneEvents.indexOf(event.id) < 0) {",
    "    next.doneEvents.push(event.id);",
    "  }",
    "  return evaluateClues(next);",
    "}",
]

# 按顺序替换占位段落
SKIP_STARTS = ("数据分为", "个人贡献以")
CONTENTS = [b for b in CONTENTS_ALL if not b[0].startswith(SKIP_STARTS)]
DATA_DESIGN = [b for b in CONTENTS_ALL if b[0].startswith("数据分为")][0]
GIT_NOTE = "提交记录见表 4.1（由 git log 自动生成），按「骨架 → 规则 → 持久化 → 界面 → 测试 → 文档」的顺序推进，每次提交都可单独回滚。"

# 数据设计没有占位段落：插到表 3.1 之后
last_el = doc.tables[6]._tbl
for block in DATA_DESIGN:
    new_p = OxmlElement("w:p")
    last_el.addnext(new_p)
    np = Paragraph(new_p, doc.tables[6]._parent)
    run = np.add_run(block)
    set_run_font(run, BODY_FONT, 12)
    pf = np.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Pt(24)
    last_el = new_p

# 图 3.2 案件状态迁移图（贴在数据设计两段之后）
state_png = os.path.join(FIG, "state.png")
if os.path.exists(state_png):
    last_par = Paragraph(last_el, doc.tables[6]._parent)
    img3 = add_picture_after(last_par, state_png, 14.5)
    cap = insert_paragraph_after(img3, "")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    try:
        cap.style = doc.styles["图表标题五号"]
    except Exception:
        pass
    run = cap.add_run("图 3.2  案件状态迁移图")
    set_run_font(run, BODY_FONT, 10.5)

# Git 说明替换掉模板里那句占位说明
for p in doc.paragraphs:
    if p.text.strip().startswith("个人贡献以"):
        for child in list(p._p):
            if child.tag != qn("w:pPr"):
                p._p.remove(child)
        run = p.add_run(GIT_NOTE)
        set_run_font(run, BODY_FONT, 12)

placeholders = [p for p in doc.paragraphs if p.text.strip().startswith("【填写提示】")]
print("placeholders:", len(placeholders), "contents:", len(CONTENTS))
assert len(placeholders) == len(CONTENTS), "占位段落数量与内容数量不一致"

anchor_map = {}
for ph, blocks in zip(placeholders, CONTENTS):
    anchor = ph
    for block in blocks:
        if block.startswith("{FIG:"):
            key = block[5:-1]
            path = os.path.join(FIG, {"arch": "arch.png", "flow": "flow.png"}.get(key, key + ".png"))
            if os.path.exists(path):
                anchor = add_picture_after(anchor, path, {"run1": 11.0, "run2": 13.5}.get(key, 15.0))
                anchor_map[key] = anchor
            else:
                anchor = body_paragraph(anchor, "【运行截图占位：运行应用后截取并替换本行】", indent=False)
        elif block == "{CODE}":
            anchor = add_code_block(anchor, CODE_LINES)
        else:
            anchor = body_paragraph(anchor, block)
    # 删除占位段落
    ph._p.getparent().remove(ph._p)

# ---------- 附录 A：真实构建 / 测试 / 打包校验输出 ----------
def tail_lines(path, n):
    if not os.path.exists(path):
        return []
    import re
    ansi = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = []
        for raw in f:
            text = ansi.sub("", raw.rstrip("\n"))
            text = "".join(ch for ch in text if ch == "\t" or ord(ch) >= 32)
            if text.strip():
                lines.append(text)
    return lines[-n:]


def sub_heading(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, BODY_FONT, 12, True)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    return p


doc.add_page_break()
doc.add_heading("附录 A  构建、测试与打包校验原始输出", level=1)
intro = doc.add_paragraph()
set_run_font(intro.add_run("以下输出由 docs/tools/check_all.ps1 在生成报告时保存，可在 docs/logs 下复核。"),
             BODY_FONT, 10.5)

sub_heading("A.1  编译（hvigorw assembleHap --no-daemon）")
build_log = tail_lines(os.path.join(ROOT, "docs", "logs", "build.log"), 12)
if not build_log:
    build_log = ["（尚未保存构建日志：执行 docs/tools/check_all.ps1 后重新生成报告即可写入）"]
add_code_block(doc.paragraphs[-1], build_log)

sub_heading("A.2  单元测试（hvigorw ... test --no-daemon）")
result_file = os.path.join(ROOT, "entry", ".test", "default", "intermediates", "test",
                           "coverage_data", "test_result.txt")
test_lines = tail_lines(result_file, 30)
if not test_lines:
    test_lines = ["（尚未执行测试）"]
add_code_block(doc.paragraphs[-1], test_lines)

sub_heading("A.3  HAP 结构校验（docs/tools/verify_hap.py）")
try:
    import subprocess
    hap_out = subprocess.check_output([sys.executable, os.path.join(ROOT, "docs", "tools", "verify_hap.py")],
                                      cwd=ROOT).decode("utf-8", "replace").splitlines()
except Exception as exc:
    hap_out = ["（校验失败：%s）" % exc]
add_code_block(doc.paragraphs[-1], [l for l in hap_out if l.strip()])

# 把模板里的图题挪到图片正下方（中文报告习惯：图题在下）
for key, prefix in (("arch", "图2.1"), ("flow", "图3.1")):
    img_par = anchor_map.get(key)
    if img_par is None:
        continue
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix) and p._p is not img_par._p:
            img_par._p.addnext(p._p)
            break

for p in doc.paragraphs:
    if "`" in p.text:
        for r in p.runs:
            if "`" in r.text:
                r.text = r.text.replace("`", "")
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if "`" in p.text:
                    for r in p.runs:
                        if "`" in r.text:
                            r.text = r.text.replace("`", "")

# 让 Word 打开时自动更新目录页码
settings = doc.settings.element
if settings.find(qn("w:updateFields")) is None:
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)

# 让目录域在打开时被视为“脏”，自动更新页码
for fld in doc.element.body.iter(qn("w:fldChar")):
    if fld.get(qn("w:fldCharType")) == "begin":
        fld.set(qn("w:dirty"), "true")

doc.save(OUT)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
