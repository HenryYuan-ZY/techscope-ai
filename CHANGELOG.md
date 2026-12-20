# Changelog

## 1.0.0

- Prepare a release-ready English README, Chinese guide, portfolio, Windows maintenance notes and a static demo fallback.
- Add optional shared-demo mode with live rules, session-scoped history and a labeled historical model example. Local model and SQLite paths remain the defaults.
- Recheck formulas, source refresh, research replay, PDF/PPTX exports and release archive contents. Public hosting and project license selection remain pending.

## 0.4.0

- 修正原生 PPTX 负柱和符号，保留数值缓存及内嵌 Excel。为分部比率统一标记 N/A 和 NM，并保存原始计算及解释。
- 将 Lenovo FY2026 示例重组为 9 页核心分析，增加分部增长贡献桥、营业利润率差桥和定向后续研究。
- 增加可重复的官方证据元数据、跨财年财务趋势、模型在线提示、审核导出状态和来源缺失拦截。
- 归档逐页渲染、浏览器回归和实测效率记录。依赖、本地 Qwen 和数据库兼容路径延续 v0.3.0。

## 0.3.0

- 新增 Executive Reporting，支持证据快照、报告历史、审核以及 PDF、原生可编辑 PowerPoint 和 JSON 下载。
- 复用公司、财年、指标筛选与本地 Qwen。报告中的财务数字仍由既有程序计算。
- Streamlit 1.57.0 与 Uvicorn 0.58.0 保持原版本，Starlette 锁定在 1.7.0。加入 ASGI 消息顺序回归。
- 新增 Windows 双服务启动、健康检查和增量升级说明。保留 v0.2.1 归档。

## 0.2.1

- 提供 Windows x64 CPython 3.12 依赖锁及双击安装、启动脚本。
- 将基础看板与可选模型分开启动。看板监听 loopback，并打印可用端口。
- 提供固定版本的 Qwen 和 Windows llama.cpp 下载、SHA-256 校验、缓存复用与错误提示。
- 更新从解压开始的 Windows 指南。财务数据、分析逻辑及阶段功能沿用 v0.2.0。

## 0.2.0

- 保留第一阶段稳定分支、标签、ZIP 与 Git bundle，第二阶段在独立分支交付。
- 增加 FY2026 官方 PDF／SEC 披露提取，保存 11 条原文证据及来源定位和文档指纹。
- 新增 AI research 工作区和规则问答，实际接入本地 Qwen2.5 模型。支持财务、增长因素与竞争战略研究。
- 检查引用、输出格式、可疑数字及证据范围。新增 SQLite 运行记录、人工确认／拒绝、带来源快照的复跑和 JSON 导出。
- 新增二阶段操作和验收记录。第三阶段尚未启动。

## 0.1.1

- 完成第一阶段 MVP 验收，归档四个核心页面截图、156 项官方披露字段核验台账和独立验收报告。
- 修复集团表格金额与百分比的文本排序，拦截不完整财年矩阵与非有限必填值。
- 补充分部零基数与零分母的 N/A 原因、实际财年期末，以及 HP 分部重分类说明。
- 下载简报时保留当前界面，回归核对草稿、审核后版本及不同财年和公司的导出。
- 增加全量指标复算、异常快照与数值表格回归测试，并归档浏览器验收命令。

## 0.1.0

- 建立 Lenovo、Dell、HP Inc. 的 FY2024–FY2026 年度研究快照，含 9 条集团数据及 24 条发行人分部数据。
- 支持公司、财年和指标筛选、趋势和横比、分部收入及利润、财报链接及指标复算。
- 增加数据检查、阈值提示、具名来源的规则简报和会话内审核清单。
- 采用 Dell FY2025 10-K 修订后的 FY2024 集团比较数据，以及 HP FY2026 附注的三年分部比较数据。
- 新增 Windows 运行指南、数据字典和阶段计划。
