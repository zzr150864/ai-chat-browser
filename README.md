# AI Chat Browser

Import, browse, search, and manage AI chat conversation history from multiple platforms. Supports Claude, Gemini, DeepSeek, and 豆包 (Doubao).

## Quick Start

```bash
# Install backend dependencies
pip install -r requirements.txt

# Build frontend
cd frontend
npm install
npm run build
cd ..

# Start (backend + frontend on http://127.0.0.1:8000)
python start.py
```

For development, run the frontend dev server separately:

```bash
# Terminal 1: Backend
python start.py

# Terminal 2: Frontend (with HMR, auto-proxies /api to backend)
cd frontend && npm run dev
```

## Features

- **Import** — Drag-and-drop AI chat export files; auto-detects platform
- **Browse** — Filter by platform, tag, favorites, archived; sort by date/title/messages
- **Search** — Full-text search with highlighted snippets (SQLite FTS5)
- **Tags** — Create, edit, assign colored tags to organize conversations
- **Stats** — Dashboard with platform distribution pie chart, timeline bar chart, summary stats
- **Export** — Export conversations as JSON, Markdown, or HTML; batch export as ZIP

## Supported Platforms

| Platform | Parser | Export Format |
|----------|--------|---------------|
| Claude | `parsers/claude.py` | JSON |
| Gemini | `parsers/gemini.py` | Google Takeout JSON |
| DeepSeek | `parsers/deepseek.py` | JSON |
| 豆包 | `parsers/doubao.py` | JSON |

## Adding a New Platform

1. Create `backend/parsers/newplatform.py`
2. Subclass `BaseParser` and implement `platform_name`, `can_parse()`, `parse()`
3. Decorate with `@register_parser`

No other files need changes — the parser registry auto-discovers it at startup.

## Tech Stack

- **Backend**: Python FastAPI + SQLAlchemy async + SQLite FTS5
- **Frontend**: React + TypeScript + Vite + Tailwind CSS + Recharts
- **Database**: SQLite (single file, zero setup)
