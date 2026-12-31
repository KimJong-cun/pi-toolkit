# Pi Local Vault

Linux 桌面版 Pi 凭据扩展。使用默认 Secret Service 密钥环，按别名调用固定操作，不提供读取密码的模型工具。

## 安装

依赖 Pi、`/usr/bin/python3`、PyGObject、`gir1.2-secret-1` 和已解锁的 GNOME Keyring。Ubuntu 环境下，将本仓库中的 `index.js`、`vault.py` 复制到新目录 `~/.pi/agent/extensions/local-vault/`，在 Pi 中执行 `/reload`。不要覆盖已有配置。

## 使用

- `/vault add example note`：保存单行敏感信息，仅本地保管。等出现遮罩输入框后再输入内容，不要把密码放在命令或聊天中。
- `/vault list`、`/vault change example`、`/vault delete example`：列出别名、修改或删除。
- `/vault add account github`：绑定 GitHub 令牌。`/vault use account github` 只向 `https://api.github.com/user` 请求公开仓库数。
- `/vault add NAME apt-update`：允许更新 APT 索引。**保留别名 `ubuntu` 还自动允许安装软件包和读取服务日志**。若不需要这些权限，请勿使用该别名。
- `/vault use NAME apt-update`、`/vault use ubuntu apt-install vim`、`/vault use ubuntu service-logs cron.service`。

## 安全边界

`vault_use` 在受信任的 Pi 交互会话中可自动调用，无逐次确认。软件包安装脚本有 root 权限，服务日志可能包含未被过滤的敏感数据并发送给模型。仅在信任软件源、模型和全部扩展时使用。默认密钥环不是同一用户进程之间的隔离边界。别名及用途不是秘密。锁定时操作失败，不自动解锁。不要提交凭据或会话数据。

实现参考 [jaraco/keyring 的 SecretService 后端](https://github.com/jaraco/keyring/blob/main/keyring/backends/SecretService.py)。本扩展不包含 SSH 登录或密钥迁移功能。
