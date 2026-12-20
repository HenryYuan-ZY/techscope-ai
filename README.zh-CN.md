# TechScope AI（中文说明）

[English README](README.md) · [正式版验收](FINAL_ACCEPTANCE_REPORT.md) · [求职作品集](docs/portfolio/README.md)
**AI-Powered Technology Competitive Intelligence & Strategy Dashboard**

科技行业竞争情报与战略分析平台

TechScope AI 通过可回查的公开财报，比较 Lenovo、Dell 和 HP Inc. 的 FY2024–FY2026 财务及分部表现。研究工作台自动生成带来源的英文简报，供分析师审核。

## 用法

1. 在 **Companies**、**Issuer fiscal year** 和 **Metric** 中选择公司、财年、指标。
2. 在 **Executive dashboard** 查看趋势、横比和指标底表。展开公式可看到输入和官方表格。
3. 在 **Competitive benchmarking** 查看原披露分部，核对期末日、分部边界及合并抵销。
4. 在 **Research workflow** 查看完整性检查与变化提示，下载 Markdown 简报。核对财年和引文后，可勾选当前页面的审核清单。
5. 在 **Sources & methodology** 找到来源与定义。现版研究摘要由规则生成，应用运行无需账户、LLM 或付费 API。

## Windows 从零开始

完整解压项目后，先双击 `setup_windows.bat`，完成后双击 `start_windows.bat`。Dashboard 默认打开 `http://127.0.0.1:8501`。验证基础功能后，可双击 `setup_qwen_windows.bat` 与 `start_qwen_windows.bat` 启用可选生成模型。Python 安装、每一步点击及排错见 [Windows 操作指南](WINDOWS_GUIDE.md)。

在 Linux 或 macOS 上可从项目目录手工启动：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Windows 可用 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` 运行回归测试。若需要复跑 Chromium 浏览器验收，先启动应用，再用项目虚拟环境安装 Playwright 和 Chromium，并运行 `tests/browser_acceptance.py`。

## 代码导览

| 路径 | 用途 |
| --- | --- |
| `app.py` | 界面、筛选、图表和下载入口 |
| `analysis.py` | 数据校验、衍生指标、分部同比和规则简报 |
| `data/` | 集团原始输入、分部输入、来源表 |
| `tests/` | 复算、异常输入与 Streamlit 交互回归 |
| [DATA_SOURCES.md](DATA_SOURCES.md) | 原始出处、取值与可比性 |
| [PROJECT_PLAN.md](PROJECT_PLAN.md) | 招聘场景、范围、阶段及验收 |
| [CHANGELOG.md](CHANGELOG.md) | 版本更新记录 |
| [AGENTS.md](AGENTS.md) | 项目开发规范 |
| [MVP_ACCEPTANCE_REPORT.md](MVP_ACCEPTANCE_REPORT.md) | 第一阶段验收报告与证据入口 |

数据更新时先核对发行人报表中的期间、币种、列报单位和比较值，将原始数值与来源 ID 加入 CSV，再运行测试并回到浏览器检查。改动公式时更新 `analysis.py`、`DATA_SOURCES.md` 和复算用例。

## 首次演示

打开 **Executive dashboard**，选择 FY2026 和 Revenue growth。展开公式，解释联想的 20.26% 是怎样从当年和上年收入算出来的。切换到 **Competitive benchmarking**，检查联想 ISG 的增长与利润率，再打开附注明确其业务边界。最后下载研究简报，说明哪些内容属于披露事实、计算及待验证假设。

## 第二阶段 · AI Research & Automation

新增 **AI research** 工作区。选择财年、公司和分析模式即可生成证据问答，查看公司财务、增长驱动和竞争战略。运行记录可以审核、从原证据复跑或下载 JSON。规则模式随应用启动。生成式模式使用单独运行的本地 Qwen 模型，调用费用为零。

- [模型设置、证据刷新与审核操作](docs/PHASE_2_OPERATIONS.md)
- [第二阶段验收报告](PHASE_2_ACCEPTANCE_REPORT.md)

## 第三阶段 · Executive Reporting

在 **Executive Reporting** 生成有官方来源的管理层 PDF 和原生可编辑 PowerPoint。报告沿用顶栏公司、财年和指标，并额外选择重点发行人与研究主题。草稿导出保留事实和计算，审核通过后才附入已校验的 AI 推断。报告记录与研究记录共用本地 SQLite 文件。

Windows 用户可用 **start_all_windows.bat** 同时启动 Dashboard 和可选 Qwen。v0.2.1 到 v0.3.0 的历史升级路径可查阅第三阶段验收报告。 [第三阶段验收报告](PHASE_3_ACCEPTANCE_REPORT.md)

## 第四阶段 · 战略研究质量和证据

Lenovo FY2026 案例把收入贡献、毛利／净运营费用率对标、产品披露和待验证问题放在一个报告中。FY2024–FY2026 已覆盖的集团财务指标可做多公司趋势查询。官方资料继续按固定来源更新，保留发布日期、证据状态及去重校验。极小分母只影响显示为 NM，原始和派生值保留到审计 JSON。

- [Windows 增量升级](WINDOWS_UPGRADE_GUIDE.md)
- [第四阶段验收报告](PHASE_4_ACCEPTANCE_REPORT.md)
- [效率评估和人工对照流程](docs/phase-4/EFFICIENCY_PROTOCOL.md)
- [Lenovo FY2026 PDF](output/pdf/techscope-lenovo-fy2026.pdf) · [可编辑 PowerPoint](output/pptx/techscope-lenovo-fy2026.pptx) · [报告证据 JSON](docs/phase-4/lenovo-report-audit.json)
