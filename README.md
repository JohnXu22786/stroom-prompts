# Stroom Prompts

整合的提示词仓库合集。

## 目录结构

| 文件夹 | 原仓库 | 说明 |
| ------ | ------ | ---- |
| `YuYongPrompt` | JohnXu22786/YuYongPrompt | 育儿提示词 |
| `HomeworkPrompt` | JohnXu22786/HomeworkPrompt | 作业提示词 |
| `ShiGePrompt` | JohnXu22786/ShiGePrompt | 诗歌提示词 |
| `XianDaiWenPrompt` | JohnXu22786/XianDaiWenPrompt | 现代文提示词 |

每个子文件夹保留原仓库完整提交历史。

## Stroom 官方助手发布

`official_assistants/catalog.json` 是 Stroom V1 助手目录。当前发布 Homework
和 ShiGe 两个官方助手；它们的 Stroom Markdown 文件位于同目录下按助手和
语义版本分层的路径中。原始提示词与许可证文件保留在各自来源目录，发布文件
只增加 Stroom V1 YAML front matter，提示词正文逐字取自对应来源版本。

每次发布请更新版本化 Markdown 路径，并重新生成目录。已发布的版本化文件应视为
不可变；提示词有变更时递增语义版本并更新生成清单。目录记录发布文件完整字节的
SHA-256，供 Stroom 下载时校验。

```sh
python3 tools/build_catalog.py       # 生成版本化文件和 catalog.json
python3 tools/build_catalog.py --check
python3 -m unittest discover -s tests -v
```

将仓库发布到 HTTPS 后，Stroom 可将 `official_assistants/catalog.json` 配置为
官方目录地址；目录中的文件路径相对于该目录 URL 所在源解析。

Stroom V1 字段和编码规范见 [Stroom 远程助手格式说明](https://github.com/JohnXu22786/Stroom/blob/main/docs/remote-assistant-format.md)。
