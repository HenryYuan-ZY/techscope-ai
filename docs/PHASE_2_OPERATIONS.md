# 第二阶段操作指南

## 选择分析模式

在 **AI research** 先选择公司和财年，再输入问题并点击 **Run research**。

- **Rules · evidence lookup** 使用核验后的金额、公式与官方原文。无需模型、账号或 API 密钥。
- **Generative AI · local Qwen** 通过本机端口请求 llama.cpp。Qwen 直接选取引用，并可生成定性推断。财务数值始终由原始证据卡显示。生成式回答使用英文，研究问题支持本阶段登记的中英文公司和主题关键词。默认运行规则模式，实际调用模型须主动选择。

示例问题：

1. `What drove Dell’s FY2026 revenue growth?`
2. `What is HP’s AI strategy in FY2026?`
3. `Compare the FY2026 competitive AI strategy of Lenovo, Dell and HP Inc.`
4. `联想 FY2026 的自由现金流是多少？`

使用 **Structured analysis for the current selection** 可以按财务表现、披露的增长驱动因素和竞争战略查看原文及来源。FY2024–FY2026 有财务指标，FY2026 有三家公司的管理层文本。跨公司时期错位与分部口径差异仍需考虑。

## 启动本地生成模型

Windows 用户可按 [一键安装与启动指南](../WINDOWS_GUIDE.md) 执行。以下是手工模型启动方式。模型单独运行，已经运行的网站无需重装。

1. 下载 llama.cpp b13526 的 Windows CPU x64 ZIP，右键解压。找到包含 `llama-server.exe` 的目录。下载 Qwen2.5-1.5B-Instruct Q4_K_M 模型，保存到一个固定目录，文件约 1.1 GB。[llama.cpp Windows 下载](https://github.com/ggml-org/llama.cpp/releases/download/b13526/llama-b13526-bin-win-cpu-x64.zip) · [Qwen 官方模型](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf)
2. 在资源管理器打开包含 `llama-server.exe` 的目录，在地址栏输入 `powershell`，按回车。将下面的模型路径换成实际保存位置，保留双引号。

   ```powershell
   .\llama-server.exe --model "C:\models\qwen2.5-1.5b-instruct-q4_k_m.gguf" --host 127.0.0.1 --port 8089 --threads 2 -c 4096 --parallel 1 --n-gpu-layers 0 --alias qwen2.5-1.5b-instruct
   ```

3. 保持模型 PowerShell 窗口开启，在另一个窗口启动 TechScope AI。可用 `Invoke-RestMethod http://127.0.0.1:8089/health` 确认模型就绪。若更改模型端口，同时在**启动应用的窗口**设置 `$env:TECHSCOPE_MODEL_PORT = "你的端口"`。
4. Windows 模型运行指令可在实机验证。本次生成式验收使用同一版本的 Linux CPU 二进制。Linux 使用发行文件中的 `llama-server` 和相同参数。模型停机后规则模式仍可运行。若 Codex Cloud 实例休眠或重启，网站预览可恢复，模型进程需要单独启动。

模型文件 SHA-256 为 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`。Windows runtime ZIP SHA-256 为 `143ba3c139075cff930f65b2a8a042e4fdfbb1494df7d594e785d2d8a5477be2`。Windows 可用 `Get-FileHash -Algorithm SHA256 "文件路径"` 检查；Linux 可用 `sha256sum`。模型为独立资产，源码 ZIP 不包含运行时或模型权重。

## 更新证据、复跑和审核

在项目目录、虚拟环境已安装依赖时执行：

```powershell
.\.venv\Scripts\python.exe ingest.py
.\.venv\Scripts\python.exe ingest.py --offline
```

第一条命令重新下载固定的三份正式披露到 `.research/filings/`，提取登记章节和句子，再替换 `data/disclosure_evidence.json`。第二条用同一份缓存复跑。章节定位或原句匹配失败时，既有证据文件保留。第一阶段核验过的 `financials.csv` 和 `segments.csv` 继续是财务计算输入。

回答会显示引用来源。核对证据和推断后，在 **Review decision** 记录确认或拒绝，填写理由并点击 **Save review**。缺引用、超范围和其他被拦截的结果只允许拒绝。**Rerun with saved evidence** 会生成新的运行记录并继承原证据快照，原决定仍可查。**Download run record** 导出 JSON，包含运行模式、模型、提示版本、引用、问题标记、复跑父记录、用时和审核决定。

SQLite 记录默认保存在 `.research_runs/runs.sqlite3`，可用 `TECHSCOPE_RESEARCH_DB` 指到其他本地路径。备份运行库时先停止应用，再复制该文件。当前安装内的运行历史共用，适合个人私有工作区。

## 费用与恢复

本地模型路线的云端 API 费用为零，使用本机 CPU 与存储。ChatGPT Plus 不提供独立 OpenAI API 额度。云端 API 方案另开通、按模型和用量付费，当前版本未配置外部转发。 [OpenAI API 价格](https://openai.com/api/pricing/)

第一阶段可用 v0.1.1 ZIP 恢复，或运行 `git clone -b main techscope-ai-v0.1.1.bundle techscope-ai-stable` 恢复含标签的历史。第二阶段按同样方式从独立 ZIP 开启，或从第二阶段 bundle 克隆 `phase-2-research`。业务数据及规范化证据随源码保存，模型和实时运行库分别管理。
