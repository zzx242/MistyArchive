# 迷雾档案 · 校园线索推理

> 《鸿蒙高级应用开发工程师认证》期末大作业 · 主题一
> DevEco Studio 26.0.1 Release（HarmonyOS SDK API 26）· ArkTS + ArkUI · Stage 模型

## 1. 作品简介

《迷雾档案》是一个校园悬疑推理应用。玩家扮演调查者，在**旧图书馆、实验楼、钟楼天台**三个场景中调查
12 个事件点，收集线索、拼出证据链，最后指认当事人。案件共有 **10 点行动力**，每个行动消耗 1—2 点，
行动点耗尽后只能提交最终指认。

核心业务规则：

- **双条件线索**：`门禁刷卡记录` 需要「门禁日志 + 值班表」，`教师卡借用登记` 需要「教师卡缺失 + 登记册签名」，两个 flag 同时满足才会进入线索本；
  `午夜录音` 需要「监控片段 + 耳机里的书页」两个 flag 同时满足，缺一不可。
- **场景联动**：实验楼需要先查到林晓的借阅权限（`flag_lab_access`）；钟楼需要先拿到耳机里的结构草图
  （`cl_earphone`）并被老周警告（`flag_warned`）。
- **三种结局**：指认错人 → 结局 C；指认正确但关键证据不全 → 结局 B；指认正确且两条关键线索齐全 → 结局 A。
- **推理验证**：「推理验证」页把 3 条命题与线索绑定（`d_tower` / `d_two` / `d_locker`），条件不足时直接列出还缺哪条线索，
  玩家先验证推理条件、再作出最终指认。
- **进度持久化**：每完成一个行动就写入 Preferences，杀进程后重新打开可以继续推理；存档损坏时自动回退新案件。

## 2. 开发环境

| 项目 | 版本 |
| --- | --- |
| DevEco Studio | 26.0.1 Release（build 261.23567.138.36.2601450） |
| HarmonyOS SDK | 26.0.1（API 26） |
| hvigor / ohpm | 6.26.22 / 26.0.1.220 |
| Node.js（IDE 自带） | v24.14.1 |
| 测试框架 | @ohos/hypium 1.0.30、@ohos/hamock 1.0.0 |
| compatible/target SDK | 5.0.0(12)（为了在 HarmonyOS 5.0.1 / API 17 的模拟器上安装运行；编译仍用 API 26） |

## 3. 目录结构

```
entry/src/main/ets/
├── entryability/EntryAbility.ets   # 应用入口，注入 Preferences 存储
├── model/CaseData.ets              # 场景 / 事件 / 线索 / 结局的静态数据
├── logic/Engine.ets                # 纯函数业务规则（可见性、行动点、线索解锁、结局判定、序列化）
├── service/Storage.ets             # SnapshotStorage 接口 + Preferences 实现 + 内存实现
├── store/CaseStore.ets             # 状态仓库：串起逻辑层与存储层，每个操作立即落盘
└── pages/Index.ets                 # 单页面 + 视图状态机（首页/探索/事件/线索本/指认/结局）
entry/src/test/LocalUnit.test.ets   # 16 条本地单元测试（含 Mock 存储）
```

## 4. 运行方法

1. 用 DevEco Studio 打开本目录（`File → Open`）。
2. `File → Project Structure → Signing Configs` 勾选 `Automatically generate signature`（需登录华为账号）。
3. 选择模拟器或真机，点击 Run。

命令行构建（不依赖 IDE 界面）：

```bash
# 需要先设置 SDK 路径
set DEVECO_SDK_HOME=D:\HarmonyOS\DevEcoStudio\sdk
hvigorw assembleHap --no-daemon
```

## 5. 测试

```bash
hvigorw --mode module -p module=entry@default -p product=default test --no-daemon
```

最近一次执行结果：`Tests run: 16, Failure: 0, Error: 0, Pass: 16, Ignore: 0`
（原始输出见 `entry/.test/default/intermediates/test/coverage_data/test_result.txt`）

覆盖范围：正常路径 8 条、边界 2 条、异常 5 条、Mock 存储 1 条，覆盖双条件解锁、行动点边界、
一次性事件重复触发、场景锁、序列化往返、损坏存档回退与三种结局分支。

## 6. 作者

- 姓名 / 学号：周子轩 / 20230313132
- 班级：23 物联 1 班
- GitHub：https://github.com/zzx242/MistyArchive

## 7. 文档与交付物

| 文件 | 说明 |
| --- | --- |
| `docs/软件需求说明书.md` | 需求、业务规则与验收标准 |
| `docs/figures/arch.png` | 系统架构图（报告图 2.1） |
| `docs/figures/flow.png` | 业务流程图（报告图 3.1） |
| `docs/鸿蒙高级应用开发工程师认证-20230313132-周子轩-期末大作业报告.docx` | 个人报告（按学院模板填写） |
| `test-run.log` | 单元测试执行日志（可选，已被 .gitignore 忽略） |