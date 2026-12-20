# TechScope AI v1.0.0 · Windows 从零开始

先启动 Dashboard（经营看板），确认图表与规则问答可用，再安装可选的 Qwen2.5-1.5B。全程无需 API 密钥或付费服务。

## 一、先启动 Dashboard

### 1. 确认电脑类型并安装 Python

1. 打开 **开始 → 设置 → 系统 → 关于**，在 **系统类型** 确认是 **基于 x64 的处理器**及 **64 位操作系统**。本安装方案适用于 Windows x64 和 Python 3.12。
2. 在 Edge 或 Chrome 下载并打开 Python 官网的 **Windows installer (64-bit)**。勾选 **Add python.exe to PATH**，保留 Python Launcher（py）组件，点击 **Install Now**。出现 **Setup was successful** 后点 **Close**。电脑已有可用的 x64 Python 3.12 时可跳过。 [Python 官方发布页](https://www.python.org/downloads/release/python-31210/) · [64 位安装程序](https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe)
3. 可选检查。在开始菜单搜索并打开 **命令提示符（Command Prompt）**，输入 `py -3.12 --version` 后按回车。显示 `Python 3.12.x` 即可继续。

### 2. 解压项目并安装依赖

1. 在 **文件资源管理器 → 下载** 中找到项目 ZIP，右键选择 **全部解压缩（Extract All）**，选择自己有写入权限的本地文件夹，例如 **文档**。打开解压后的 `techscope-ai` 子文件夹，确认能看到 `app.py`、`data` 和 `setup_windows.bat`。资源管理器若隐藏扩展名，脚本类型会显示为 **Windows 批处理文件**。
2. 双击 **`setup_windows.bat`**。它会创建项目专用的 `.venv`，安装 `requirements-windows.txt` 中锁定的 Windows 依赖，再检查财务数据与本地存储。首次需要联网下载约 94 MiB 的预编译依赖，无需安装编译器。
3. 等到显示 **Setup complete** 后按任意键关闭。失败时窗口会保留错误，pip 日志在项目的 `.research\windows-setup.log`。

### 3. 启动并验收基础网站

1. 双击 **`start_windows.bat`**，保持命令窗口打开。默认浏览器通常会打开 [本地 Dashboard](http://127.0.0.1:8501/)。若未自动打开，在 Edge 或 Chrome 地址栏输入窗口中 **Dashboard** 后面的完整地址。8501 被占用时会尝试 8502–8510，请以窗口显示的地址为准。
2. 在 **Executive dashboard** 选 **FY2026** 和 **Revenue growth**，确认图表出现，Lenovo 收入同比显示 **20.26%**。然后到 **AI research** 选择 **Rules · evidence lookup**，输入 `What was Lenovo's free cash flow in FY2026?`，点击 **Run research**，确认显示 USD 2.16bn 和出处。此时不需要打开模型。
3. 停止时在启动窗口按 **Ctrl+C**。如果询问是否终止批处理，输入 **Y** 后按回车。下次只需双击启动脚本。

需要从命令行看清完整错误时，在包含 `app.py` 的资源管理器地址栏输入 **cmd** 并按回车，然后逐行运行：

```bat
setup_windows.bat
start_windows.bat
```

## 二、Dashboard 可用后，再配置本地 AI

### 4. 一键下载并校验模型

1. 回到项目文件夹，双击 **`setup_qwen_windows.bat`**。阅读下载提示后按任意键。首次下载约 **1.15 GB**，建议预留至少 **2 GB** 空间。
2. 脚本从 Qwen 官方 Hugging Face 仓库的固定提交下载 4 位量化模型，并从 llama.cpp 官方 GitHub 下载 b13526 Windows CPU x64 运行时。大小和 SHA-256（文件指纹）均匹配后才保留文件和解压运行时。已通过检查的文件会直接复用。 [Qwen 官方模型与固定提交](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) · [llama.cpp 官方发布](https://github.com/ggml-org/llama.cpp/releases/tag/b13526)
3. 等窗口显示 **Model setup complete** 再关闭。下次开机无需重复下载。

### 5. 启动 Qwen 并验证生成式回答

1. 双击 **`start_qwen_windows.bat`**。脚本再次核对模型和运行时，通过后以 CPU 模式启动。保持模型和 Dashboard 两个窗口打开。
2. 在 Edge 或 Chrome 的新标签打开 [模型健康检查](http://127.0.0.1:8089/health)。看到 `{"status":"ok"}` 再继续。模型刚加载时可稍等并刷新标签。
3. 回到 Dashboard，在 **AI research** 选择 **FY2026** 和 **Generative AI · local Qwen**，输入 `What drove Dell’s FY2026 revenue growth?`，点击 **Run research**。检查结果标有 **Generative AI · local Qwen** 或模型名，并能打开 Dell 10-K 引用。定性解释经人工核对后再使用。
4. 暂时不需要生成式问答时，在模型窗口按 **Ctrl+C**。Dashboard 和规则模式可以继续使用。

### 手工核对文件指纹

在项目的资源管理器地址栏输入 **powershell** 并回车，执行：

```powershell
Get-FileHash -Algorithm SHA256 ".research\windows-qwen\qwen2.5-1.5b-instruct-q4_k_m.gguf"
Get-FileHash -Algorithm SHA256 ".research\windows-qwen\llama-b13526-bin-win-cpu-x64.zip"
```

| 文件 | 官方 SHA-256 |
| --- | --- |
| `qwen2.5-1.5b-instruct-q4_k_m.gguf` | `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` |
| `llama-b13526-bin-win-cpu-x64.zip` | `143ba3c139075cff930f65b2a8a042e4fdfbb1494df7d594e785d2d8a5477be2` |

指纹字母大小写不影响比对。如果文件大小或指纹不符，重新运行 **setup_qwen_windows.bat**。脚本会先验证新副本再替换受损文件。

若脚本下载失败、但浏览器可以访问官方站点，你也可以用两个直链手工下载。在项目下打开或创建 `.research\windows-qwen`，把下载完成的两个文件放进去并保留原文件名，再双击 **setup_qwen_windows.bat** 进行校验和解压。 [Qwen 模型下载](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf) · [llama.cpp Windows CPU 下载](https://github.com/ggml-org/llama.cpp/releases/download/b13526/llama-b13526-bin-win-cpu-x64.zip)

## 常见问题

| 现象 | 处理 |
| --- | --- |
| `64-bit Python 3.12 and the Python launcher (py) are required` | 安装 x64 Python 3.12，保留 **Python Launcher**，重开命令窗口并执行 `py -3.12 --version`。 |
| `Project files are missing`，或双击后窗口很快关闭 | 选择 **全部解压缩**。从同时包含 `app.py` 和 `data` 的文件夹运行。按上文的 cmd 步骤运行可留住错误。 |
| `.venv` 无法使用 | 若它来自另一台电脑或 Python 版本，关闭网站后把它改名为 `.venv-old`，再双击安装脚本。 |
| pip 下载中断或证书报错 | 确认能访问 PyPI，再重新运行安装。企业或学校代理请使用网络管理者批准的设置。日志位于 `.research\windows-setup.log`。 |
| Windows 本地也灰屏 | 确认命令窗口还开着，地址是窗口打印的 **127.0.0.1** 地址。打开同一地址末尾加 `/_stcore/health`，例如 [8501 健康检查](http://127.0.0.1:8501/_stcore/health)。如果显示 `ok` 但页面仍灰，用 Edge 或 Chrome 的 InPrivate／无痕窗口复测。仍有问题时按 **F12 → Console**，记录第一条红色错误及启动窗口报错。 |
| Qwen 端口 8089 已占用 | 若模型健康检查已经返回 `ok`，查看是否有正在运行的 Qwen 窗口。若确认为其他程序占用，可关闭该程序，或在两个 cmd 窗口中分别执行 `set TECHSCOPE_MODEL_PORT=8090`，再各自启动 Dashboard 和 Qwen，健康检查地址也改用 8090。 |
| Windows 明确提示缺少 `VCRUNTIME140.dll` 或 `MSVCP140.dll` | 从微软官网下载 x64 Visual C++ Redistributable 后重试。若报错仅发生在 Qwen 窗口，可以先用基础看板和规则模式。 [微软官方运行库](https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist) |

启动脚本仅监听 **127.0.0.1**，下载保留 HTTPS 验证。操作不需要关闭防火墙、杀毒软件或浏览器防护。Codex 云端预览与本地地址是两条独立的访问路径。

## 包内内容与验证范围

ZIP 包含 v0.2.0 的源码、原始项目数据快照、配置和验收资产，以及新增的批处理、辅助程序、Windows 依赖锁和本指南。Windows 预编译依赖在首次安装时从 PyPI 获取，模型和 Windows 运行时在可选步骤下载。

在 Linux 云端确认了 Windows CPython 3.12 x64 的 45 个依赖都有可用的预编译包，并校验了下载的 Windows 运行时 ZIP 和模型字节。Dashboard 及模型问答均通过本地浏览器验证。Windows 批处理及 Windows 模型二进制仍需在你的电脑上首次实跑。

## v0.3.0 · 双服务启动

从 v0.2.1 升级时，请使用 [Windows 增量升级指南](WINDOWS_UPGRADE_GUIDE.md)。在完成依赖升级后，双击 **start_all_windows.bat** 可启动看板并尝试启动 Qwen。启动器检查本机端口和健康状态，会复用已运行的看板及身份匹配的 Qwen。可先运行 **start_windows.bat** 单独使用 Dashboard。Qwen 首次下载仍按本页第二部分操作。

v0.3.0 用户无需重新下载模型。请按 [v0.4.0 增量升级](WINDOWS_UPGRADE_GUIDE.md) 原目录覆盖项目文件，并用 Lenovo FY2026 示例验证 PowerPoint 的负数和 NM 显示。

## v1.0.0 运维与回滚

已有 v0.4.0 时，先退出 Dashboard 和 Qwen，再备份 `.research_runs`、自定义数据库文件及现用源码 ZIP。按增量说明覆盖，依赖锁未改，继续使用原模型。应用首页打开后先对比三家公司 FY2026，再用生成式模式复测 Dell，并打开一条旧记录。需要回滚时停服务并还原 v0.4.0 源文件及其配套备份。定期在服务停止后复制历史数据库，勿上传数据库、`.venv` 或权重目录。

- 诊断启动问题时先看窗口输出和实际端口，默认 Dashboard 8501、Qwen 8089。启动器会识别已就绪服务；碰到其他应用占用优先释放明确识别的应用或按启动提示使用备用端口。
- 财务更新前保留旧 CSV 和来源版本，对照原表核对财年、单位和勾稽。官方叙述材料更新用 `ingest.py` 先写候选文件，审阅差异再替换。旧记录继续保留原证据。
- 在 PowerShell 从项目目录运行 `.\.venv\Scripts\python.exe` 的完整命令见英文 README 和验收报告。复跑可用独立测试数据库。
