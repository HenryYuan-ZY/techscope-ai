# TechScope AI v1.0.0 · Windows 增量升级

适用于已在同一台 Windows x64 电脑运行 v0.4.0 的安装。正式版继续使用现有 Python 环境和 Qwen 模型。

1. 停止 Dashboard 和 Qwen 的旧窗口。复制原项目的 `.research_runs` 到独立备份目录，并保留 v0.4.0 ZIP。如果设置过 `TECHSCOPE_RESEARCH_DB`，备份它指向的文件。
2. 将新版 ZIP **全部解压缩**到单独目录。进入新解压的 `techscope-ai` 文件夹，复制其中的项目文件，再粘贴到**原项目文件夹**，选择替换同名文件。保留原目录的 `.venv`、`.research\windows-qwen` 和 `.research_runs`。发布包内没有这三个本地资源。
3. 双击 **start_all_windows.bat**。新版沿用 v0.4.0 的依赖锁，现有环境可直接复用。遇到缺包错误时双击 **setup_windows.bat** 后再启动。等待窗口显示 Dashboard 和 Qwen 已就绪，再打开窗口给出的本机页面。
4. 选择三家公司、FY2026、Revenue growth，进入 **Executive Reporting**，重点发行人选 **Lenovo**。先用 **Evidence & calculations** 生成草稿，再使用 **Generate local Qwen inference** 进行审核练习。通过后下载 PDF、PPTX 和 JSON。
5. 在 PowerPoint 打开 PPTX，确认趋势页 **FY2024 = −8.21%**，负柱向下。选中图表并点击 **图表设计 → 编辑数据**，确认有带负号的数值和可编辑工作簿。在 HP 附录看 Corporate Investments 的营业利润率 **NM**，核对 JSON 中仍有原始 `-10600`。
6. 检查草稿状态、确认后的 AI 推断，以及拒绝后的审计 JSON。拒绝时页面关闭正式文件下载。旧报告保留原快照，应用新口径时请重新生成。
7. 可从旧数据库打开既有研究并复跑。若需回退，关闭服务后用原 v0.4.0 ZIP 把源文件复原，也可另解压 v0.4.0 到新目录，再指向备份数据库。

正式版通过 Linux 的 LibreOffice、Chromium 和本地 Qwen 复验。Windows 脚本和 PowerPoint 原生渲染由你的实机二次验收。 [完整 Windows 启动指南](WINDOWS_GUIDE.md)
