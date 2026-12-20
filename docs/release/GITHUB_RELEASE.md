# GitHub release preparation | 等待确认

**当前状态。** 发布 ZIP 和 GitHub 准备包均为本地审查材料。Git bundle 用于完整历史恢复，可离线导入现有 Git 环境。首次公开发布建议使用已审核的快照 ZIP，以便精确控制上传内容。

## 发布前的决定

1. 确认 GitHub 仓库名、公开范围和对外展示署名。
2. 确认项目代码许可证及第三方材料边界。建议 Apache-2.0，MIT 是更短的替代选项。当前未选定，项目未附加开源授权。发行方的公告、引用和品牌保持原权利归属。 [第三方材料清单](THIRD_PARTY.md)
3. 确认公开演示方案，以及是否公开样例 PDF、PPTX、截图和少量可回查研究引文。审核报告数据不含个人历史。跨境访问与公共资源限制另行测试。 [在线演示方案](ONLINE_DEMO.md)

## Windows 初学者流程（授权后执行）

1. 解压 **GitHub 准备包** 到新文件夹。用资源管理器打开“查看 → 显示 → 隐藏的项目”。打开 README 并检查计划上传内容；这里不复制旧安装目录，也不复制任何模型、虚拟环境或个人 SQLite。
2. 安装 [GitHub Desktop](https://desktop.github.com/) 并登录自己的 GitHub 账户。选 **File → New repository**，设置本地目录和仓库名。初始 License 先保持 None，直到你作出选择。打开创建的目录，把审查包中 `techscope-ai` 内的文件复制进去，保留其结构。
3. 回到 GitHub Desktop 的 **Changes**，确认变更。按已批准的授权添加相应 LICENSE 和必要 NOTICE 后，使用 **Commit to main**。点击 **Publish repository** 时，先保留默认私有选项供预览。对外公开由仓库所有者另行确认。
4. 在 GitHub 网页依次检查 README、普通浏览器下载的报告、截图、许可证和 Issues 范围。准备对外后在 **Settings → General → Danger Zone → Change repository visibility** 确认目标和公开影响，再按网页的确认步骤操作。
5. 如需公开发行，打开 **Releases → Draft a new release**，以审查后的提交创建 `v1.0.0` 标签。保留草稿供最终核对。发布后用未登录浏览器打开仓库与资产，把已验证的仓库和演示链接加入 README 与 One-Pager。

公开 GitHub 快照无需附带完整 Git bundle。保留内部历史 ZIP/bundle 作为恢复资产。若需保留公开 Git 历史，应先逐提交审查，再配置远端。
