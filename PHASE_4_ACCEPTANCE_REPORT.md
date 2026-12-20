# TechScope AI v0.4.0 第四阶段验收报告

本报告记录第四阶段开发者复验。云端执行环境为 Linux、Chromium、LibreOffice 和现有 Qwen2.5-1.5B-Instruct。v0.3.0 已由项目负责人在 Windows 实机验收。v0.4.0 的 Windows 升级、Microsoft PowerPoint 原生渲染及第三方独立审核等待项目负责人验收。

## 验收结果

| 项目 | 结果与边界 |
| --- | --- |
| PPTX 负值 | 复现旧版在 LibreOffice 中把 `-8.21` 渲染成正值。原始 Excel 与 OOXML 数值缓存已有负号。仅调整标签格式仍复现。在原生柱系列显式设置 `invertIfNegative=0`，并固定标签格式和坐标轴留白后，FY2024 负柱位于零轴下方，标签为 `-8.21`。已检查 XML、内嵌工作簿、渲染提取文本和图形。 |
| 比率口径 | 缺失／非有限输入及零分母显示 N/A。负分母、绝对值不足 USD 10m 的非零分母、绝对比率达到 1,000% 的情况显示 NM。HP Corporate Investments 原始收入 USD 1m、分部结果 USD −106m、计算利润率 −10,600% 保留在审计快照。阈值是产品口径。 |
| Lenovo FY2026 策略案例 | 集团增长 20.26%，营业利润率 3.93%。Dell 分别为 18.80% 和 7.18%，HP Inc. 分别为 9.46% 和 5.13%。按各公司披露的 FY 标签对照并保留真实期末与会计口径。差桥定位毛利率与净运营费用率的算术贡献，跨公司成本、产品组合及定价因果仍需验证。 |
| 分部增长与科技证据 | 收入变动桥含 IDG 约 USD 8.40bn、ISG 约 USD 4.66bn、SSG 约 USD 1.57bn、抵销与重分类约 USD −0.64bn，未取整合计勾稽至集团增量。ISG 收入增长 32.12%、利润率 0.38%，SSG 利润率 22.35%。AI PC、服务器、TruScale、Qira 和 Hybrid AI 采用设备、基础设施及服务分层视角。披露中的潜在线索及财年后事项单独标记。 |
| 资料刷新 | 在线重取 3 份发行人正式披露，提取 16 条证据，复现已提交的语料字节。固定来源更新支持离线复跑、日期、类型、去重和文档指纹。部分 Lenovo 产品发布端点返回 HTTP 401，示例改用官方财报里的相关披露。本版覆盖同一组公司和有证据的主题，实时资讯订阅和跨年定性披露仍缺。 |
| AI 研究问答 | Chromium 实跑 Dell FY2026 本地模型，引用及审核复跑通过。Lenovo 多公司利润率差异可通过规则模式拉取确定性分析。实际本地模型对三家公司 FY2024–FY2026 财务趋势返回 6 条引用，历时 10.946 秒，保留确定性数值、不添加定性推断。缺证据、模型离线及无效引用有阻断。复杂问题的语义准确性仍需人工检查。 |
| 生成式报告与审核 | 实际使用本地 Qwen 生成 Dell FY2026 报告并进行 QA 审核。Draft 的 PDF/PPTX 标注草稿并省略 AI 推断；Confirmed 两种格式均带已审推断；Rejected 的网页保留记录及 JSON，关闭正式文件下载。确认前后快照指纹相同。审核示例为测试记录。 |
| 管理层报告 | Lenovo 示例 9 页核心分析和 7 页附录，PDF 和 PPTX 均 16 页。实际渲染两套全部页面并检查边界、结论、链接及签名数值。PPTX 有 3 个原生图表、3 个内嵌 Excel 工作簿和 4 个原生表格。图表、表格和文字编辑后重新打开验证。 |
| 产品与兼容 | Chromium 验证阶段一公司、财年、指标筛选和下载，阶段二问答、审核、证据快照和复跑，阶段三报告生成、保存和三类导出。延续既有 Windows 脚本和依赖锁，数据库及模型可原样复用。新增预览图、模型状态及证据发布日期。本轮采用小范围界面调整。 |
| 自动化 | 34 项单元及回归测试通过，540 组公司、财年、指标、主题与同业范围组合完成双格式生成及打开。测试含 LibreOffice 负号、来源缺失导致的双格式导出失败、离线、比率质量、报告审核和 ASGI 兼容。 |
| 效率 | 5 项任务各执行 3 轮，本机预置数据下全部通过对应质量断言。记录机器耗时与质量标准。人工研究用时及人工审核用时尚未采集。 |

## 证据与复跑

- [自动化测试全日志](docs/phase-4/automated-tests.log) · [浏览器回归日志](docs/phase-4/browser-regression.log) · [导出组合复验](docs/phase-4/export-matrix.log)
- [Dashboard](docs/phase-4/screenshots/01-executive-dashboard.png) · [Competitive Benchmarking](docs/phase-4/screenshots/02-competitive-benchmarking.png) · [Research Workflow](docs/phase-4/screenshots/03-research-workflow.png) · [Sources & Methodology](docs/phase-4/screenshots/04-sources-methodology.png)
- [本地 AI Research](docs/phase-4/screenshots/05-local-ai-answer.png) · [Executive Reporting](docs/phase-4/screenshots/06-executive-reporting.png) · [LibreOffice 负值渲染截图](docs/phase-4/screenshots/07-negative-pptx-render.png)
- [Lenovo FY2026 PDF](output/pdf/techscope-lenovo-fy2026.pdf) · [Lenovo FY2026 可编辑 PPTX](output/pptx/techscope-lenovo-fy2026.pptx) · [Lenovo 报告 JSON](docs/phase-4/lenovo-report-audit.json)
- [Dell AI 研究审核记录](docs/phase-4/review/dell-local-research-confirmed.json) · [报告 Draft](docs/phase-4/review/dell-report-draft.json) · [报告 Confirmed](docs/phase-4/review/dell-report-confirmed.json) · [报告 Rejected](docs/phase-4/review/dell-report-rejected.json)
- [Lenovo 多公司解释](docs/phase-4/review/lenovo-benchmark-rules.json) · [本地三公司多年度研究](docs/phase-4/review/three-year-trend-local.json)
- [系统真实效率记录](docs/phase-4/efficiency-system-runs.csv) · [人工对照实验方案](docs/phase-4/EFFICIENCY_PROTOCOL.md) · [成对记录表](docs/phase-4/efficiency-paired-template.csv)

从项目目录在 Windows PowerShell 运行以下命令，可复跑自动化测试及机器耗时基线。LibreOffice 渲染测试另需 `soffice` 和 Poppler 的 `pdftotext` 在 PATH 中。

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe evaluate_workflows.py --rounds 3 --output .research\efficiency-retest.csv
```

## Windows 实机复验

1. 关闭旧服务，备份原 SQLite，再按增量指南覆盖文件。双击 `start_all_windows.bat`，验证现有模型、Python 环境及历史研究可复用。
2. 用证据模式生成 Lenovo FY2026 报告。在 PowerPoint 核对负柱、内嵌工作簿和 HP 的 NM 标记。
3. 用本地 Qwen 生成 Dell FY2026 报告，核对 Draft、Confirmed 的网页和出口文档，再另建一个记录检查 Rejected 路径。
4. 按效率协议测试单一任务的系统时间、实际人工审核时间及手工研究用时。完成配对并通过一致质量标准后，再计算差值。

发行保存 v0.4.0 标签、ZIP 及完整 Git bundle。v0.3.0 标签、源码 ZIP 和 bundle 仍可恢复。模型缓存与本地研究数据库由各自安装保留。维持本地运行，API 费用为零。 [Windows 增量升级](WINDOWS_UPGRADE_GUIDE.md)
