# Pi Toolkit

在 Windows 和 Linux 上部署 [Pi](https://github.com/earendil-works/pi)，用 `pi-manager` 管理全局模块和项目级扩展。保留官方 Pi 核心，配置、扩展和技能通过清单安装。非官方项目。

## 已有 Pi：挑选模块

需要 Git 和 Python 3.10+。克隆后先预览，已有配置不必重装。Linux 把下文 `python` 换成 `python3`。

```sh
git clone https://github.com/KimJong-cun/pi-toolkit.git
cd pi-toolkit
python -X utf8 pi-manager list
python -X utf8 pi-manager install design-intelligence --dry-run
python -X utf8 pi-manager install design-intelligence
```

在 Pi 执行 `/reload`。要在其他目录直接使用 `pi-manager`，有 Node.js 24+ 和 npm 时在仓库根目录运行 `npm install -g --ignore-scripts .`，保留此工作副本。也可始终用 Python 执行脚本绝对路径。

## 新机器：一键安装

先克隆仓库并审阅安装脚本。仅适用于全新 `~/.pi/agent`，使用普通用户运行，不要删除已有配置。Windows x64 双击 `setup.cmd`（需 WinGet、OpenSSH）；Linux x64/ARM64 在仓库运行 `bash setup.sh`（现代 glibc、Bash，缺少系统依赖时需要 apt/dnf 和 sudo）。

安装器会安装或调整 Node.js、Pi 1.12.0、语言服务、OfficeCLI 和 RTK，修改 PATH，注册管理命令，安装通用模块及 LSP 依赖。Windows 使用全局 npm，Linux 使用 `~/.local/share/pi-toolkit`。首次运行 Pi 会联网加载 `core/settings.json` 中的包。请先核对来源和版本。

一键安装沿用 OpenAI Responses 兼容配置。输入不带凭据的 HTTPS API 基址；`core/models.example.json` 是示例，不保证提供商支持所列模型或定价。密钥只在会话中提供，不写入仓库。Windows 重开终端后自行设置 `PI_CODEX_API_KEY`；Linux 交互启动器可提示输入。其他提供商请使用已有 Pi 的模块安装方式。

## 命令

```sh
pi-manager doctor                   # 查看路径和外部工具
pi-manager list                     # 已存在文件数 / 清单文件数，不代表内容一致
pi-manager install                  # 基础配置、主题、代理、设计与 Office 技能
pi-manager install all --dry-run    # 另含 RTK 和定制 LSP，不含敏感扩展或 DLC
pi-manager install all
pi-manager deps                     # 用锁文件安装本地 LSP 依赖
pi-manager backup                   # 临时目录中备份已安装的清单文件
pi-manager update all --dry-run     # 仅比较本地检出版本
pi-manager update all               # 干净 main 分支快进，再安装通用模块
```

默认目录 `~/.pi/agent`，管理器支持 `PI_CODING_AGENT_DIR`。`install` 离线复制，不安装外部工具。`update` 不带参数只同步基础模块，支持指定模块。不同内容在写入前报错，核对后才用 `--replace`；不删除其他文件。现有 `settings.json`、`models.json` 不自动合并。已安装基础版后再加 LSP 时，请手动合并 `core/settings.json` 的 `extensions` 和 `packages`，避免重复启用 LSP。备份不含会话、模型、设置和认证文件；自定义模块可能含私密数据，及时把临时备份移到安全位置。

以下模块即使 `install all` 也不会启用：

- `pi-manager install global-memory`：先读 [配置与隐私说明](extensions/global-memory/README.md)。需要本地 Hindsight、Qwen 和单独的路由配置，使用默认用户目录。筛选可能误判，召回内容会进入模型上下文。
- `pi-manager install local-vault`：仅限 Linux 桌面。先审阅 [密钥环与管理员权限说明](extensions/local-vault/README.md)。

## 可选项目模块

公开仓库不包含私有模块，基础安装不会拉取私有内容。只在主动调用 `pi-manager dlc` 时使用 Git HTTPS 临时克隆私有仓库，需要已获授权的 Git 凭据；也可设置 `PI_DLC_DIR` 指向可信的本地模块仓库根目录。请勿在公开项目提交私有安装文件。

```sh
pi-manager dlc list
pi-manager dlc install NAME --dry-run
pi-manager dlc install NAME
```

把 NAME 替换为清单名称。只写当前项目的 `.pi/`。只安装可信来源的模块，并在启用前审查内容。

## 维护与许可

- `manifests/modules.json` 映射全局文件。项目模块源另行提供 `index.json` 数组，每项包含 `name`、`version` 和 `description`，与 `NAME/manifest.json` 一致；安装文件放在 `NAME/.pi/` 下。
- `python -X utf8 tests/test_manager.py -v` 在临时目录验证安装、冲突保护、备份、路径隔离与模拟项目模块。设计技能的可选浏览器测试需 Playwright 和浏览器：`node skills/design-intelligence/tests/verify.mjs`。
- 自有代码采用 [MIT](LICENSE)。第三方许可、外部依赖和未分发的内容见 [第三方说明](THIRD_PARTY.md)。不要提交个人配置、实际稿件、密钥、日志或记忆库。
