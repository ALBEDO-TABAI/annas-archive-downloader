# 📚 aget — Anna's Archive Book Downloader

[English](#english) | [中文](#中文)

---

## 中文

**aget** 是一个基于 Playwright 浏览器自动化的电子书下载工具，通过 [Anna's Archive](https://annas-archive.li) 搜索并下载电子书。

### ✨ 功能特点

- 🔍 **智能搜索** — 支持中文、英文等多语言书名搜索
- 📖 **格式过滤** — 可按 EPUB、PDF、MOBI 等格式筛选
- 🌐 **语言过滤** — 支持中文、英文、日文、韩文等 8 种语言
- 📊 **结果展示** — Rich 表格展示搜索结果（标题、格式、大小）
- ⬇️ **多源下载** — 优先 Slow Download，回退 LibGen 镜像
- 🔑 **会员支持** — 支持 Anna's Archive 会员 key 快速下载
- 🤖 **自动模式** — `--auto` 自动下载第一个结果

### 🚀 快速开始

```bash
# 1. 安装依赖
pip3 install playwright click rich
playwright install chromium

# 2. 搜索并下载
./aget "百年孤独"

# 指定语言和格式
./aget "深度学习" --lang zh --format pdf

# 自动下载第一个结果
./aget "machine learning" --auto
```

### 📋 命令参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `QUERY` | — | 搜索关键词（必填） | — |
| `--format` | `-f` | 格式过滤（epub/pdf/mobi 等） | 全部 |
| `--lang` | `-L` | 语言过滤（zh/en/ja/ko 等） | 全部 |
| `--output` | `-o` | 下载目录 | `~/Downloads/NEWBOOK` |
| `--headless` | — | 无头模式（无浏览器窗口） | 有头模式 |
| `--limit` | `-l` | 最大结果数 | 10 |
| `--url` | — | Anna's Archive 镜像地址 | `https://annas-archive.li` |
| `--auto` | — | 自动下载第一个结果 | 关闭 |
| `--key` | `-k` | 会员 key（或 `ANNAS_KEY` 环境变量） | — |

### 🌍 支持语言代码

| 代码 | 语言 | 别名 |
|------|------|------|
| `zh` | 中文 | `chinese`, `中文` |
| `en` | 英文 | `english`, `英文` |
| `ja` | 日文 | `japanese`, `日文` |
| `ko` | 韩文 | `korean` |
| `de` | 德文 | `german` |
| `fr` | 法文 | `french` |
| `ru` | 俄文 | `russian` |
| `es` | 西班牙文 | `spanish` |

### ⚙️ 工作原理

1. 启动 Chromium 浏览器（防反自动化检测）
2. 访问 Anna's Archive 搜索页面
3. 自动处理 Cloudflare 验证
4. 解析搜索结果（标题、格式、大小、年份）
5. 用户选择目标书籍
6. 优先尝试 Slow Download（免费用户可用）
7. 失败则回退 LibGen 镜像下载
8. 保存到指定目录

### 🔧 常见问题

- **Cloudflare 拦截**：默认有头模式已优化，如被拦截请等待 5-10 秒
- **镜像不可用**：用 `--url` 切换镜像（域名经常变化）
- **下载失败**：部分书籍需要会员，可设置 `--key` 或 `ANNAS_KEY` 环境变量

---

## English

**aget** is a Playwright-based ebook downloader that searches and downloads books from [Anna's Archive](https://annas-archive.li).

### ✨ Features

- 🔍 **Smart Search** — Search by title in any language
- 📖 **Format Filter** — Filter by EPUB, PDF, MOBI, etc.
- 🌐 **Language Filter** — Support for 8+ languages
- 📊 **Rich Display** — Formatted table with title, format, and size
- ⬇️ **Multi-Source** — Slow Download first, LibGen mirror fallback
- 🔑 **Member Support** — Anna's Archive member key for fast downloads
- 🤖 **Auto Mode** — `--auto` downloads the first result automatically

### 🚀 Quick Start

```bash
# 1. Install dependencies
pip3 install playwright click rich
playwright install chromium

# 2. Search and download
./aget "python programming"

# With language and format filters
./aget "百年孤独" --lang zh --format epub

# Auto-download first result
./aget "deep learning" --lang en --auto
```

### 📋 CLI Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `QUERY` | — | Search query (required) | — |
| `--format` | `-f` | Filter by format (epub/pdf/mobi) | All |
| `--lang` | `-L` | Filter by language (zh/en/ja/ko) | All |
| `--output` | `-o` | Output directory | `~/Downloads/NEWBOOK` |
| `--headless` | — | Run without browser window | Headed |
| `--limit` | `-l` | Max results to show | 10 |
| `--url` | — | Anna's Archive mirror URL | `https://annas-archive.li` |
| `--auto` | — | Auto-download first result | Off |
| `--key` | `-k` | Member key (or `ANNAS_KEY` env) | — |

### ⚙️ How It Works

1. Launches Chromium with anti-detection measures
2. Navigates to Anna's Archive search page
3. Handles Cloudflare JavaScript challenges
4. Parses results (title, format, size, year)
5. User selects a book from the table
6. Tries Slow Download first (free users)
7. Falls back to LibGen mirror if needed
8. Saves the file to the output directory

### 🔧 Troubleshooting

- **Cloudflare blocks**: Default headed mode works best. Wait 5-10 seconds if challenged.
- **Mirror unavailable**: Use `--url` to switch mirrors (domains change frequently).
- **Download fails**: Some books require membership. Set `--key` or `ANNAS_KEY` env var.

---

## 📄 License

MIT
