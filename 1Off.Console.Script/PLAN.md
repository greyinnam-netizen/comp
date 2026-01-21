# Headless Bookmark Scraper - Implementation Plan

## Overview
Fully automated headless browser scraper using Playwright to extract Twitter/X bookmarks.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    scrape.py (CLI)                      │
├─────────────────────────────────────────────────────────┤
│  login      │  Headed browser, manual login, save cookies│
│  scrape     │  Headless, load cookies, auto-scroll      │
│  export     │  Convert captured data to JSON/MD/CSV     │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                     auth.py                             │
│  - save_session(cookies_path)                           │
│  - load_session(cookies_path) -> bool                   │
│  - is_logged_in(page) -> bool                           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   scraper.py                            │
│  - intercept_bookmarks(page) -> list[dict]              │
│  - scroll_until_end(page)                               │
│  - extract_all(headless=True) -> BookmarkCollection     │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                    Output                               │
│  - bookmarks.json (COMP-compatible format)              │
│  - session.json (saved cookies for reuse)               │
└─────────────────────────────────────────────────────────┘
```

## Files

```
1Off.Console.Script/
├── PLAN.md              # This file
├── requirements.txt     # playwright
├── scrape.py           # CLI entry point
├── auth.py             # Session/cookie management
├── scraper.py          # Core scraping logic
├── session.json        # Saved cookies (gitignored)
└── output/
    └── bookmarks.json  # Extracted data
```

## Implementation Steps

### Step 1: Setup
- Create requirements.txt with playwright
- Basic CLI structure with argparse

### Step 2: Auth Module (auth.py)
- `login()`: Open headed browser to twitter.com/login
  - Wait for user to complete login (including 2FA if needed)
  - Detect successful login (URL change or element presence)
  - Save cookies to session.json
- `load_session()`: Load cookies into browser context
- `verify_session()`: Check if session still valid

### Step 3: Scraper Module (scraper.py)
- Setup network interception for GraphQL bookmark responses
- Navigate to twitter.com/i/bookmarks
- Auto-scroll with smart detection:
  - Scroll down
  - Wait for new content
  - Check if reached end (no new items)
  - Repeat until done
- Parse intercepted responses into tweet objects
- Return COMP-compatible format

### Step 4: CLI (scrape.py)
```bash
# First time: login and save session
python scrape.py login

# Subsequent: headless scrape
python scrape.py scrape -o bookmarks.json

# Options
python scrape.py scrape --headed    # Watch it run
python scrape.py scrape --limit 100 # Stop after N bookmarks
```

## Key Design Decisions

1. **Two-phase auth**: Login once (headed), scrape many (headless)
2. **Cookie persistence**: JSON file, easy to backup/restore
3. **Network interception**: Capture API responses, not DOM scraping
4. **Smart scrolling**: Detect end-of-content, handle rate limits
5. **COMP-compatible output**: Same JSON schema as existing tools

## Anti-Detection Measures

- Use realistic viewport size
- Add random delays between scrolls
- Use stealth mode if needed (playwright-stealth)
- Respect rate limits, back off on errors

## Error Handling

- Session expired → prompt re-login
- Rate limited → exponential backoff
- Network error → retry with delay
- Partial data → save what we have, resume later

## Timeline

1. Setup + Auth: 15 min
2. Scraper core: 20 min
3. CLI + integration: 10 min
4. Testing: 10 min

Total: ~55 min

## Dependencies

```
playwright>=1.40.0
```

## Ready to Build
