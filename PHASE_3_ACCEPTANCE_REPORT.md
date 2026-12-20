# TechScope AI 第三阶段验收报告

**v0.3.0 · Automated Strategic Reporting & Text-to-PPT**

## 交付范围

在原 Dashboard 增加 **Executive Reporting**。公司、发行人财年和财务指标沿用顶栏，页面另选重点公司、研究主题及规则、本地 Qwen 或同范围已确认的研究结果。英文报告含 Executive Summary、Financial Performance、Competitive Benchmarking、Business Segment Analysis、Growth Drivers & Management Disclosures、Risks & Opportunities、Strategic Implications 和 Sources & Methodology。

同一 SQLite 快照用于两个导出格式，附带输入、来源链接、原始披露摘录、审核决定及快照指纹。草稿可导出并标为 DRAFT，定性 AI 推断仅在确认后进入报告。拒绝报告仍可下载审计 JSON。较早财年明确标注定性证据不足。现有财务数据、分析程序和第二阶段问答程序与 v0.2.1 逐文件比对一致。

## 实测记录

| 检查 | 结果 |
| --- | --- |
| 自动化 | 29 项 Python 测试通过，包含财务复算、来源编号、同一快照、PDF 注释链接、PPTX 原生对象、审核门槛与服务端口检查。 |
| 范围与格式 | 90 组公司／财年／指标组合全部完成 PDF 和 PPTX 导出。分部按发行人口径展示，年度区间不同，在对标表列出实际期末日。 |
| 英文报告浏览器 | Chromium 实测选择 Dell、Growth drivers、本地 Qwen，生成草稿、确认审核、下载 PDF／PPTX／JSON，再刷新打开保存的报告。核对导出中的快照哈希未因审核改变。 |
| PDF 打开与排版 | Dell FY2026 示例共 20 页，使用 Poppler 渲染逐页检查。验证 PDF 引用链接，检查了可提取文字的位置。交付样例保留草稿标识。 |
| PPTX 打开与编辑 | LibreOffice Impress 成功打开并渲染同样 20 页。验证两张原生图表、两份嵌入 Excel 工作簿、四张原生表格及文本框。修改副本中的标题与图表数据、保存后重新打开，确认可编辑。未在 Microsoft PowerPoint 实机验证。 |
| 阶段一回归 | Chromium 验证原 4 个核心入口、全部筛选、图表悬停、N/A、来源与 Markdown 下载。 |
| 阶段二回归 | Chromium 在真实本地模型上验证问答、引用、审核、复跑、拒绝及 JSON 导出。阶段三报告的 Qwen 推断同样通过实跑。 |
| Windows 依赖和启动 | 已下载并检查 49 个 CPython 3.12 x64 依赖包。Linux 下运行同一 Python 启动协调器，二次运行成功复用 Dashboard 和 Qwen。Windows 双击批处理与增量覆盖需在用户实机复跑。 |

Dell FY2026 三公司示例的营业收入同比为 **18.80%**，期末为 **2026-01-30**。其增长说明保留了 Dell 对 AI 优化服务器和商业产品销售的披露。本地模型对这两条证据作定性概括，报告中保留 D26-ISG 和 D26-CSG 的来源。这里的活动属于披露解释和算术复核，报告对市场份额、预测和风险概率不填默认值。 [Dell FY2026 10-K](https://www.sec.gov/Archives/edgar/data/1571996/000157199626000008/dell-20260130.htm)

## ASGI 兼容验证

在 Linux 用带 Content-Encoding 的正常 HTTP 响应复现了报错。Streamlit 1.57.0 的定制 GZip responder 与 Starlette 1.11.2 的响应头发送顺序不匹配。将 Starlette 锁定为 **1.7.0** 后，identity 和 gzip 两条响应路径均按 start → body 顺序通过。Streamlit **1.57.0** 和 Uvicorn **0.58.0** 保持原版本。Windows 原先的网页请求未在该电脑上现场抓取，本次结论来自同样错误的可重复测试及浏览器回归。

## 版本、运行费用和实机边界

- 用户已在 Windows 实机验证 v0.2.1 Dashboard 和 Qwen。本次记录的 **5.53 秒**是用户报告的 Dell FY2026 问答实测数据，属于第二阶段样本。
- v0.2.1 稳定 ZIP 和 Git bundle 继续保留。升级可原目录覆盖项目文件并更新虚拟环境依赖，原有 1.1 GB 模型与 SQLite 无需重新下载或初始化。
- 本阶段未调用付费 API。Windows 新版脚本、实际 PowerPoint 和本地原目录升级仍需用户实机确认。第四阶段未启动。

[报告示例 PDF](output/pdf/techscope-dell-fy2026.pdf) · [可编辑 PPTX](output/pptx/techscope-dell-fy2026.pptx) · [Windows 增量升级](WINDOWS_UPGRADE_GUIDE.md)
