# Apifox JSON to Markdown Converter

一个将 Apifox 导出的 JSON 文档自动转换为 Markdown 格式的 Python 工具。

## 功能特性

- **完整保留层级结构** - 保持文档的目录上下级关系
- **HTML 实体解码** - 自动解码 HTML 十六进制实体（如 `&#x5DF2;`）和十进制实体
- **内部链接处理** - 将 Apifox 特殊链接格式（`apifox://link/pages/XXXXX`）转换为 Markdown 锚点链接
- **特殊标记转换** - 支持转换 Apifox 特殊标记：
  - `:::info`、`:::tip`、`:::warning`、`:::caution` 等信息块
  - `<Steps>`、`<Step>` 步骤标签
  - `<TipInfo>` 提示标签
  - `<sub>` 下标标签
- **自动生成目录** - 根据文档结构自动生成目录索引
- **日志记录** - 按日期分页记录转换日志，方便追踪和调试

## 环境要求

- Python 3.7+
- 无需额外依赖包（仅使用 Python 标准库）

## 安装

克隆或下载本项目到本地：

```bash
git clone https://github.com/vhu231/apifox-json-covert-to-markdown.git
cd apifox-json-covert-to-markdown
```

## 使用方法

### 方式一：命令行指定文件

```bash
python apifox_to_markdown.py <输入文件.json> [输出文件.md]
```

**参数说明：**
- `<输入文件.json>`：必需，Apifox 导出的 JSON 文件路径
- `[输出文件.md]`：可选，输出的 Markdown 文件路径（不指定则自动生成）

**示例：**

```bash
# 指定输入文件，自动生成输出文件名
python apifox_to_markdown.py Wusound悟声-使用指南.apifox.json

# 同时指定输入和输出文件
python apifox_to_markdown.py input.apifox.json output.md
```

### 方式二：自动检测

如果不指定输入文件，脚本会自动查找当前目录下的 `.apifox.json` 文件：

```bash
python apifox_to_markdown.py
```

## 输出说明

转换后的 Markdown 文档包含：

1. **文档标题** - 来自 Apifox 项目名称
2. **生成信息** - 包含转换时间戳
3. **目录结构** - 自动生成的文档目录
4. **正文内容** - 按层级组织的文档内容

## 日志文件

程序运行时会在 `logs/` 目录下生成日志文件：

- 文件命名格式：`convert_YYYY-MM-DD.log`
- 记录内容：转换开始、成功、错误等信息
- 按日期分页，便于查看和管理

## 项目结构

```
apifox-json-covert-to-markdown/
├── apifox_to_markdown.py          # 主程序
├── logs/                           # 日志目录（自动生成）
│   └── convert_YYYY-MM-DD.log     # 按日期的转换日志
├── .gitignore                      # Git 忽略配置
├── README.md                       # 项目说明文档
└── *.apifox.json                   # Apifox 导出的 JSON 文件（示例）
```

## 从 Apifox 导出 JSON

1. 打开 Apifox 项目
2. 选择要导出的文档集合
3. 点击"导出" -> "导出为 JSON"
4. 保存导出的 JSON 文件（建议使用 `.apifox.json` 扩展名）

## 注意事项

- 确保输入的 JSON 文件格式正确，符合 Apifox 导出标准
- 转换过程中会自动处理特殊字符和 HTML 实体
- 生成的 Markdown 文件使用 UTF-8 编码
- 日志文件按日期保存在 `logs/` 目录，不会被 Git 追踪

## 示例输出

转换前（Apifox JSON）:
```json
{
  "info": {
    "name": "API 文档"
  },
  "docCollection": [
    {
      "name": "使用指南",
      "items": [
        {
          "name": "快速开始",
          "content": "&#x6B22;&#x8FCE;使用..."
        }
      ]
    }
  ]
}
```

转换后（Markdown）:
```markdown
# API 文档

> 本文档由 Apifox JSON 自动转换生成
> 转换时间: 2026-02-05 12:00:00

---

## 目录
- **使用指南**
  - 快速开始

---

# 使用指南

## 快速开始

欢迎使用...
```

## 常见问题

**Q: 转换失败怎么办？**
A: 检查 `logs/` 目录下的日志文件，查看详细错误信息。

**Q: 支持哪些 Apifox 特殊标记？**
A: 支持 info/tip/warning/caution 信息块、Steps 步骤标签、TipInfo 提示等。

**Q: 生成的 Markdown 文件可以在哪里查看？**
A: 支持所有标准 Markdown 渲染器，如 GitHub、GitLab、Typora、VS Code 等。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 作者

vhu231

## 更新日志

### v1.0.0 (2026-02-05)
- 初始版本发布
- 支持 Apifox JSON 到 Markdown 转换
- 完整的 HTML 实体解码
- 内部链接处理
- 自动生成目录
- 按日期分页的日志系统
