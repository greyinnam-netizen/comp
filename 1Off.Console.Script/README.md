# COMP Bookmark Scraper

Automated bookmark extraction from Twitter/X using headless browser.

## Quick Start

```bash
# 1. Install dependencies
pip install playwright
playwright install chromium

# 2. Login (one-time, opens browser)
python scrape.py login

# 3. Scrape (headless, automatic)
python scrape.py scrape
```

## Commands

### Login
```bash
python scrape.py login
```
Opens a browser window. Log in to Twitter/X manually (handles 2FA).
Session is saved to `session.json` for reuse.

### Scrape
```bash
# Default: headless, unlimited, outputs bookmarks.json
python scrape.py scrape

# Custom output file
python scrape.py scrape -o my_bookmarks.json

# Watch it run (headed mode)
python scrape.py scrape --headed

# Limit number of bookmarks
python scrape.py scrape --limit 100
```

### Status
```bash
python scrape.py status
```
Check if session exists and is ready.

## How It Works

1. **Login phase**: You log in manually in a visible browser. Cookies are saved.
2. **Scrape phase**: Headless browser loads cookies, navigates to bookmarks, scrolls automatically.
3. **Capture**: Network requests are intercepted to capture bookmark data as Twitter loads it.
4. **Export**: Data is saved in COMP-compatible JSON format.

## Output Format

```json
{
  "extracted_at": "2026-01-20T12:00:00.000Z",
  "source": "twitter.com/i/bookmarks (headless)",
  "count": 500,
  "tweets": [
    {
      "id": "1234567890",
      "text": "Tweet content...",
      "author": "username",
      "author_name": "Display Name",
      "created_at": "Wed Jan 20 12:00:00 +0000 2026",
      "url": "https://twitter.com/username/status/1234567890",
      "retweet_count": 42,
      "favorite_count": 100,
      "media": [],
      "links": [],
      "hashtags": []
    }
  ]
}
```

## Files

```
1Off.Console.Script/
├── scrape.py           # CLI entry point
├── auth.py             # Login & session management
├── scraper.py          # Core scraping logic
├── requirements.txt    # Dependencies
├── session.json        # Saved cookies (auto-created)
├── bookmarks.json      # Output (auto-created)
├── PLAN.md            # Implementation plan
└── README.md          # This file
```

## Using with COMP

After scraping, process with COMP CLI:

```bash
# Convert to Markdown
python ../comp.py extract bookmarks.json -o bookmarks.md

# Convert to CSV
python ../comp.py extract bookmarks.json -o bookmarks.csv
```

## Troubleshooting

**"No session found"**
- Run `python scrape.py login` first

**"Session expired"**
- Run `python scrape.py login` again

**Scraping stops early**
- May have hit rate limit, try again later
- Use `--headed` to watch and debug

**Browser not found**
- Run `playwright install chromium`

## Session Management

- Session saved in `session.json`
- Typically valid for days/weeks
- Re-login when expired
- Keep `session.json` private (contains auth cookies)

## Notes

- Respects Twitter's rate limits with random delays
- Auto-detects end of bookmark list
- Safe to interrupt (Ctrl+C) - won't corrupt data
- COMP-compatible output for further processing
