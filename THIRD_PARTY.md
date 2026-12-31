# 第三方说明

根目录 MIT 许可只适用于本项目自有部分。以下材料保留各自许可，安装和再次分发时应保留相应声明。

| 目录 | 上游及许可 |
| --- | --- |
| `agents/`、`extensions/subagent/` | [Pi 示例](https://github.com/earendil-works/pi)，Earendil Inc.，[MIT](extensions/subagent/LICENSE) |
| `extensions/pi-lsp-global/` | 定制版 [pi-lsp-extension](https://www.npmjs.com/package/pi-lsp-extension)，Sam Painter，[MIT](extensions/pi-lsp-global/LICENSE) |
| `extensions/rtk/rtk.ts` | [rtk-ai/rtk](https://github.com/rtk-ai/rtk/blob/master/hooks/pi/rtk.ts)，原始 blob `3cf891c85e4313b6697fb7645d88442cd5676e8c`，[Apache-2.0](extensions/rtk/LICENSE) |

设计技能的方法参考见 [SOURCES.md](skills/design-intelligence/SOURCES.md)。OfficeCLI 技能为本项目独立编写的精简指引，不包含 OfficeCLI 程序或上游技能全文。

安装脚本、`core/settings.json` 和 LSP 锁文件列出的外部软件由用户安装时获取，遵循各自的许可和服务条款。未打包Impeccable、find-skills、ssh-skill、memory-brain、个人案例、模型权重或凭据。需要相关功能时请自行核对上游授权及依赖；引用文件缺失时不能假定已经加载。
