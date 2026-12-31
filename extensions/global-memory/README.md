# Pi Hindsight Global Memory

为 Pi 增加跨项目记忆。原有 Hindsight 插件继续管理各项目库；本扩展仅访问 `coding-agent::global`，不扫描历史记录。仅当用户输入命中长期偏好或“全局记住”提示时，调用本地 Qwen 筛选，异步提交给 Hindsight。筛选可能误判，不能视为保密边界。召回内容会进入主模型上下文。

## 安装

1. 准备 Pi、官方 Hindsight 插件和本地 Hindsight 服务（测试版本 1.4.1，`http://127.0.0.1:9077`）。通过官方 API 或控制台创建独立库 `coding-agent::global`，启用 Observations。不要将项目路由指向这个库。
2. 准备兼容 Chat Completions 的本地 `Qwen3-8B` 服务，地址 `http://127.0.0.1:18088/v1/chat/completions`。两个接口均按本地免鉴权配置，仅限可信本机。推理服务和权重不在本仓库内。
3. 复制 `global-memory.ts` 到 `~/.pi/agent/extensions/`。创建 `~/.pi/agent/global-memory/`，将 `routing.example.json` 复制为其中的 `routing.json`。已有配置请勿覆盖。`since` 是会话创建时间下限（Unix 毫秒），0 不限制创建时间；只接受新会话时填入安装时的 `Date.now()` 值。分叉会话不参与。
4. `/reload` 后新建会话。发送“全局记住：所有项目默认先给结论”，待后台处理完成后运行 `/global-memory` 检查。

## 命令

- `/global-memory`：列出最多 20 条全局记忆及 ID。
- `/global-memory block` 或 `/global-memory allow`：排除或恢复当前项目的全局读写，不影响官方项目库。默认全部参与。
- `/global-memory forget ID`：用实际 UUID 替换 ID，标记该记忆失效。

不要提交本机 routing.json、服务日志、凭证或记忆数据。
