---
name: annas-archive-downloader
description: Download ebooks from Anna's Archive using Playwright browser automation. Use when user wants to search and download books by title, author, or ISBN. Supports format/language filtering, auto-download, and member key authentication.
---

# Anna's Archive Downloader (aget)

Automated ebook downloader using Playwright browser automation.

## Quick Start

```bash
# 1. Install dependencies
pip3 install playwright click rich
playwright install chromium

# 2. Download books
./aget "百年孤独" --lang zh --format epub
./aget "python programming" --auto
./aget "深度学习" -L 中文 -f pdf
```

## CLI Options

| Option | Description |
|--------|-------------|
| `QUERY` | Search query (required) |
| `--format / -f` | Format filter (epub/pdf/mobi) |
| `--lang / -L` | Language filter (zh/en/ja/ko/de/fr/ru/es) |
| `--output / -o` | Output directory |
| `--headless` | Run without browser window |
| `--limit / -l` | Max results (default: 10) |
| `--url` | Mirror URL |
| `--auto` | Auto-download first result |
| `--key / -k` | Member key (or `ANNAS_KEY` env) |

## How It Works

1. Launches Chromium → searches Anna's Archive
2. Handles Cloudflare challenges automatically
3. Displays results in a Rich table
4. User selects a book → downloads via Slow Download or LibGen fallback
5. Saves to output directory

## Troubleshooting

- **Cloudflare**: Use headed mode (default), wait 5-10s
- **Mirror down**: `--url https://annas-archive.se` (domains change)
- **Need member**: Set `--key` or `ANNAS_KEY` env var
