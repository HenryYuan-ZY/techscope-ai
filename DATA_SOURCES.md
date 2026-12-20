# TechScope AI 数据来源与指标定义

## 覆盖范围

FY2024–FY2026 年度集团和业务分部数据。所有金额来自发行人以 USD 列报的合并数据。联想原表是千美元，入库前除以 1,000 变为百万美元。Dell、HP Inc. 原表以百万美元列报。集团看板的金额以十亿美元显示，计算保留底表精度。

| 公司 | FY2024 期末 | FY2025 期末 | FY2026 期末 | 口径 |
| --- | --- | --- | --- | --- |
| Lenovo | 2024-03-31 | 2025-03-31 | 2026-03-31 | HKFRS，FY2026 对应 FY2025/26 |
| Dell | 2024-02-02 | 2025-01-31 | 2026-01-30 | US GAAP，均为 52 周，FY2023 为 53 周 |
| HP Inc. | 2024-10-31 | 2025-10-31 | 2026-10-31 | US GAAP |

同一 FY 标签表示发行人的财年名称，跨公司比较存在时间差。集团结果受季节性、汇率、会计规则和业务组合影响。收入同比按报告币种计算，未做恒汇率、并购、通胀或财年日历调整。HP Inc. 与 Hewlett Packard Enterprise 是不同发行人。

## 一手披露

- **L24** 联想 FY2023/24 年度业绩公告，第 18 页提供 FY2023 收入基数。[合并利润表](https://doc.irasia.com/listco/hk/lenovo/annual/2024/res.pdf#page=18)
- **L25** 联想 FY2024/25 年度业绩公告，提供 FY2024、FY2025 及分部比较数。[合并利润表](https://doc.irasia.com/listco/hk/lenovo/annual/2025/res.pdf#page=18) · [现金流量表](https://doc.irasia.com/listco/hk/lenovo/annual/2025/res.pdf#page=22) · [分部附注](https://doc.irasia.com/listco/hk/lenovo/annual/2025/res.pdf#page=25)
- **L26** 联想 FY2025/26 年度业绩公告，提供 FY2026 数据及 FY2025 交叉核对。[合并利润表](https://doc.irasia.com/listco/hk/lenovo/annual/2026/res.pdf#page=18) · [现金流量表](https://doc.irasia.com/listco/hk/lenovo/annual/2026/res.pdf#page=22) · [分部附注](https://doc.irasia.com/listco/hk/lenovo/annual/2026/res.pdf#page=25)
- **D25** Dell FY2025 Form 10-K，提供 FY2024 修订数据、FY2025 及 FY2023 收入基数。FY2024 毛利、营业利润、净利润均使用修订值。旧版 FY2024 10-K 披露营业利润 USD 5,211m，修订后为 USD 5,411m。[FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1571996/000157199625000034/dell-20250131.htm#ib762dd1709394243afecfaaebb63008b_28) · [旧版 FY2024 10-K](https://www.sec.gov/Archives/edgar/data/1571996/000157199624000036/dell-20240202.htm)
- **D26** Dell FY2026 Form 10-K，提供 FY2026 数据及 FY2024、FY2025 比较数。[FY2026 10-K](https://www.sec.gov/Archives/edgar/data/1571996/000157199626000008/dell-20260130.htm#ieecfa9cdffdd430cb1da4c02ab2461d3_31)
- **H25** HP Inc. FY2025 Form 10-K，提供 FY2024、FY2025 集团数据和 FY2023 收入基数。[FY2025 10-K](https://www.sec.gov/Archives/edgar/data/47217/000004721725000071/hpq-20251031.htm#i1c2325f687ff4822b85707611093f93f_94)
- **H26** HP Inc. FY2026 Form 10-K，提供 FY2026 集团数据。HP 将 Print-as-a-Service 从 Corporate Investments 转入 Printing，并按新口径重列 FY2024、FY2025 分部比较数据，集团收入和利润未因此调整。应用三个年度统一采用 FY2026 附注的分部数字。[合并利润表](https://www.sec.gov/Archives/edgar/data/47217/000004721726000057/hpq-20261031.htm#i1a17ed26632841f8b12a2e0c746799d6_94) · [分部附注](https://www.sec.gov/Archives/edgar/data/47217/000004721726000057/hpq-20261031.htm#i1a17ed26632841f8b12a2e0c746799d6_115)

完整的表格定位保存在 [data/sources.csv](data/sources.csv)。集团底表分别保留当年合并报表、比较基数和分部来源 ID。财年止日、修订与分部比较值以来源表的可见列为准。

## 指标定义

| 指标 | 定义 | 分析限制 |
| --- | --- | --- |
| Revenue 收入 | 集团合并营业收入 | 受经营规模、范围和期间影响 |
| Revenue Growth 收入同比 | (本年收入 ÷ 上年收入 − 1) × 100% | FY2024 的上年只存同比基数 |
| Gross Profit 毛利 | 合并毛利，复算为收入 − 营业成本 | 各发行人成本分类可能不同 |
| Gross Margin 毛利率 | 毛利 ÷ 收入 × 100% | 需要结合产品组合解读 |
| Operating Profit 营业利润 | 报告的集团营业利润 | 包含发行人各自列报的费用 |
| Operating Margin 营业利润率 | 营业利润 ÷ 收入 × 100% | 年度变化用百分点 |
| Net Profit 净利润 | 集团合并税后利润，含适用的非控股权益 | 与归母净利润数字可能不同 |
| R&D Expense 研发费用 | 合并利润表列报的研发费用 | 资本化及其他分类的研发成本可能未包含 |
| R&D Intensity 研发费用率 | 研发费用 ÷ 收入 × 100% | 跨公司对比只能反映列报费用强度 |
| Free Cash Flow 自由现金流 | 经营活动现金净流入 − 现金流量表资本投入 | 分析自定义口径，跨公司仅作方向性解读 |
| Segment Margin 分部利润率 | 列报分部经营业绩 ÷ 分部收入 × 100% | 分部定义、内部交易和成本分摊不同 |

自由现金流的资本投入采用正数录入。Lenovo 使用 PP&E 购置、在建工程付款及无形资产付款之和。Dell 使用资本开支与资本化软件开发支出总额。HP 使用 PP&E 及购入无形资产投资行，FY2025 报表在该行标为净额，FY2026 报表沿用同期对比数并更改行标题。自由现金流对同一发行人的趋势更有意义。

## 分部与质量控制

Lenovo IDG 包含 PC 与其他智能设备，ISG 为基础设施方案，SSG 为服务及解决方案。Dell CSG 为客户端业务，ISG 含服务器、网络、存储。HP Personal Systems 与 Printing 独立列报。分部营收及利润保留原披露，展示内部抵销、Corporate and other 或 Other 的收入桥接。分部名称相同也需要核对产品边界和成本分配。上年分部收入缺失或非正时，同比显示 N/A。本年分部收入非正时，分部利润率显示 N/A。

首版从官方 PDF 或 iXBRL/HTML 表格取值。验收重新提取七份来源文件，逐字段对照项目底表。程序执行 6 项运行时检查，包括完整公司财年矩阵和主键唯一性、日期与分母有效性、必录有限数值与来源存在、收入减成本复算、分部收入桥接及跨年收入基数一致性。验收测试独立复算全部集团与分部指标。[第一阶段逐字段核验台账](docs/acceptance/source-reconciliation.csv)

变化提示使用绝对收入同比 ≥ 10% 或绝对营业利润率变化 ≥ 1 个百分点。阈值是 MVP 的筛选规则。研究简报的业务解释标注为假设，分析师应回看公开披露、验证驱动因素并保留审核判断。

## 第二阶段 · 管理层证据

按固定章节重新下载 L26、D26、H26，从联想年度业绩公告与 Dell、HP Form 10-K 提取 11 条管理层陈述。每条保留发行人、财年、原文、定位标签、源文件链接和 SHA-256 指纹。PDF 文本只规范化换行空格和断行连字符，SEC 原文从指定 HTML 锚点之后提取。刷新失败保留原证据库。管理层归因属于披露方陈述，分析师需要核对适用范围。

问答先按公司、财年与主题筛选已核验的财务指标和原文。数字及引用链接由应用从证据卡回填。模型可选择引用、生成定性推断，推断在审核前保持草稿。数字越权、引用越权、部分同行漏引、输出格式失败和无证据的问题会被拦截。定性叙述仅覆盖 FY2026，财务覆盖延续 FY2024–FY2026。 [规范化证据库](data/disclosure_evidence.json) · [操作指南](docs/PHASE_2_OPERATIONS.md)

## 第三阶段 · 报告快照与引用

Executive Reporting 沿用原财务输入及 `analysis.py` 的确定性计算，展示数值保留两位，原始精度随 JSON 快照保存。财务图表使用选定指标，分部按发行人的分类和重列口径展示。财年结束日随对标表显示。页内方括号为来源编号，PDF 和 PPTX 来源附录含可点击的官方链接。PPTX 还在对应备注保存引用网址。

报告快照保留输入、组财务和分部原始行、当时使用的证据卡、AI 推理记录及 SHA-256 指纹。报告审核状态独立存于 SQLite 的 `executive_reports` 表。管理层原文仅覆盖 FY2026。先前财年仍生成财务和分部内容，同时标注定性证据缺口。市场份额、预测、风险概率及因果结论没有补默认值。

## 第四阶段 · 资料范围和异常展示

`disclosure_evidence.json` 存有 FY2026 的 16 个可复跑原文片段。Lenovo 公告日期为 2026-05-22，Dell 和 HP Inc. 10-K 的 EDGAR filingDate 分别为 2026-03-16、2026-12-04。片段保存财年、发布日期、披露类别、更新状态与文件指纹。Qira 为财年结束后的发布事件。AI 服务器 pipeline 是管理层披露的潜在商机口径。两者均不得当成当期实现收入。固定来源流程用 `python ingest.py` 在线刷新或加 `--offline` 重放，证据 ID 或正文重复时中止替换。当前未接入实时新闻源。

分部利润率和分部收入同比使用统一质量门槛。未披露或零分母显示 N/A；负基数、小于 USD 10m 的正基数、或绝对值达 1,000% 的比率显示 NM。阈值为工具的解释性规则。HP Corporate Investments FY2026 的 USD 1m 收入、USD -106m 分部结果和原始 -10,600% 仍保存在审计快照。

Lenovo 同比桥将各分部的美元收入变动加合并抵销／其他调节的变动，核对至集团收入变动。营业利润率对标桥是毛利率差减净运营费用负担差，净运营费用负担是毛利率减营业利润率的会计余项。两种桥均不提供价格、业务组合或竞争差距的因果估计。
