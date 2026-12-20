# 在线演示部署决策

## 建议

以 **Streamlit Community Cloud** 作为交互演示候选，以 **静态作品集 ZIP + 可下载报告和录屏** 作为可靠的备用交付。交互版保持 Dashboard、Benchmarking、Research Workflow、Sources & Methodology 及 Executive Reporting。实时研究和报告使用确定性规则。Dell Qwen 段落明确标为历史测试实例，实际本地实时模型另走 Windows 演示路径。

| 方式 | 访问、成本和维护 |
| --- | --- |
| Streamlit Community Cloud | 公开示例无需招聘者安装软件。官方提供免费部署，受应用资源及休眠政策约束。需要 GitHub 仓库及部署方账户、权限，冷启动和大陆网络访问质量待实测。托管端不启动 Qwen 或本地端口代理。 [平台说明](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started) · [运维说明](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) |
| Hugging Face CPU Basic Space | CPU 免费层可以作为备选，部署 Streamlit 应通过 Docker SDK，额外维护镜像并验证休眠、配额与访问。未选择为首发。 [平台说明](https://huggingface.co/docs/hub/spaces-overview) |
| 静态文件或 GitHub Pages | 静态页面、图、可下载报告和已录内容可独立使用。没有实时筛选和推理。静态 ZIP 可直接离线打开，应与在线链接一同准备以降低地区网络影响。GitHub Pages 也存在访问和使用限制。 [Pages 限制](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) |

## 授权后部署

1. 在审查过的仓库选择批准的分支，应用入口为 `app.py`，Python 选 3.12。入口和依赖锁保持与本地相同。
2. 按平台 **Advanced settings → Secrets** 使用顶层 TOML `TECHSCOPE_PUBLIC_DEMO = "1"`，或设同名环境变量。值为运行模式开关。任何真实凭据由部署者在平台管理。启动后必须看到 **Hosted demo · Live rules only**，且无法选择实时生成模式。检查失败时立即暂停应用分享，纠正配置。
3. 用两个未登录／隔离的浏览器会话验证研究记录互相隔离。运行规则研究、导出三类报告、验证官方链接，并检查静态实例的来源和提示文字。临时记录随会话释放，不承诺重启持久化。真实个人历史仅保存在本地。
4. 用大陆网络在桌面和手机上测量首开及冷启动，检查关键页面静态资源、PDF/PPTX 下载和 SEC/交易所外链。记录时间、网络类型、失败步骤。地区可达性无法由云端 Linux 测试替代。
5. 公开访问之前等待项目负责人确认部署平台及传播方式。应用链接迟滞或地区不可达时，把静态 ZIP、2–3 分钟录屏或简短演示脚本与 PDF 一并提供给招聘者。录屏需由项目负责人按脚本录制。

本方案保留仓库只读发布的选择。用同一引擎在 Linux 验证了规则模式和独立浏览器会话，托管商的实际容量、审核及长时稳定性仍待测试。
