# TechScope AI v1.0.0 | 最终发布验收

本报告记录正式版候选在独立 Linux 工作区的复验。项目负责人对 v0.4.0 的 Windows 网站、研究和导出验证，以及其委托的独立 AI 审查，作为上游版本验收保留。正式版 Windows 增量覆盖由项目负责人复验。

| 范围 | 结果 |
| --- | --- |
| 财务与来源 | 9 条集团与 24 条分部输入及来源 CSV 与 v0.4.0 一致。逐条重核原 156 项来源对账台账与现有 CSV。用 Decimal 对 9 条集团记录独立复算同比、三项比率与自由现金流，另核对毛利恒等式和分部勾稽。重取 Lenovo、Dell、HP 的 3 份官方披露，16 条定性证据重跑结果与已提交语料逐字节相同。 |
| 商业结论 | Lenovo FY2026 同比 20.26%、营业利润率 3.93%，相对 Dell、HP Inc. 的组内位置正确。分部增长桥含抵销，营业利润率差桥说明算术贡献。同行财年、组合与会计口径差异在案例及导出中保留。 |
| PDF 与 PPTX | Lenovo 两份输出均 16 页。逐页渲染检查图表、表格及引用，负数 −8.21% 与 HP 的 NM 均在正确页面。PPTX 有 3 个原生图表及 3 个内嵌工作簿，修改图表、表格和文字后重新打开验证。PDF 使用 ReportLab 随附的 TrueType 子集嵌入以稳定离线渲染。 |
| 运行回归 | 34 项自动化测试通过。540 组参数完成 PDF 与 PPTX 生成和打开，覆盖全部公司、财年、报告指标、研究主题及两种公司范围。Chromium 实跑 Dashboards、筛选、Markdown、引用及报告下载。 |
| AI、审核与复跑 | 用现有本地 Qwen 实跑 Dell，验证引用、人工审核、异常问题阻断、历史持久化和证据复跑。生成式报告测试 Draft、Confirmed、Rejected 三态及其导出。案例标注为 QA 或历史演示。 |
| 共享演示 | Linux 上测试两个独立 Chromium 访客会话，甲方可生成规则问答和下载 PDF、PPTX、JSON，乙方不见甲方历史。生成式选项在演示模式关闭，历史 Dell 案例标记清晰。静态页面保留作品与证据入口。外部托管与大陆真实网络测试待确认。 |
| Windows 与恢复 | 锁定依赖及 Windows 批处理沿用 v0.4.0。启动协调器、端口占用、现有服务复用、模型缓存校验及 ASGI 顺序由 Linux 测试覆盖。保留原 v0.4.0 ZIP、bundle、Git 标签和私有 SQLite 备份。Windows v1.0.0 双击及原目录升级未在本轮 Linux 环境运行。 |
| 发布范围 | 发布 ZIP 及 GitHub 审查快照只含版本化源码、说明、依赖声明、源数据和审核过的示例。未打包虚拟环境、模型权重、个人研究库或原始财报全文。许可证及公开发布待项目负责人确认。 |
| 效率 | 保留 15 条真实系统运行记录以及人工对照实验。未采集配对手工／审核耗时，未宣称效率提升比例。 |

实验使用受控研究样本和规则。项目支持战略研究，不提供持续资讯订阅、实时市场份额、投资建议、预测或未核验的因果判断。小模型的复杂措辞与推断仍需人工核对。发行版未付费部署。

## 审查材料

- [测试摘要](docs/release/verification.txt) · [第五阶段线上方案](docs/release/ONLINE_DEMO.md) · [GitHub 发布准备](docs/release/GITHUB_RELEASE.md) · [第三方依赖清单](docs/release/THIRD_PARTY.md)
- [Windows 用户及维护指南](WINDOWS_GUIDE.md) · [Windows 增量升级](WINDOWS_UPGRADE_GUIDE.md)
- [作品集目录](docs/portfolio/README.md) · [历史实测记录](docs/phase-4/efficiency-system-runs.csv)

## 历史验收

[阶段一](MVP_ACCEPTANCE_REPORT.md) · [阶段二](PHASE_2_ACCEPTANCE_REPORT.md) · [阶段三](PHASE_3_ACCEPTANCE_REPORT.md) · [阶段四](PHASE_4_ACCEPTANCE_REPORT.md)
