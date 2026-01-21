# COMP - Twitter Bookmark & News Aggregation Compiler

A minimalist toolkit for extracting, organizing, and compiling Twitter/X bookmarks and likes.

## Features

- **Archive Extraction**: Parse Twitter data exports (likes, tweets, bookmarks)
- **Headless Scraper**: Automated bookmark extraction via Playwright
- **Multiple Formats**: Export to JSON, Markdown, CSV
- **Zero Dependencies**: Core library uses Python stdlib only

## Quick Start

### Extract from Twitter Archive

```bash
# Extract likes from downloaded archive
python comp.py extract path/to/archive.zip -o likes.json

# Export to Markdown
python comp.py extract path/to/archive -o bookmarks.md

# Show archive info
python comp.py info path/to/archive -t likes
```

### Scrape Live Bookmarks (Headless)

```bash
cd 1Off.Console.Script

# Setup
pip install playwright
playwright install chromium

# Login once (opens browser)
python scrape.py login

# Scrape headlessly
python scrape.py scrape -o bookmarks.json
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/comp.git
cd comp

# Core functionality - no dependencies needed
python comp.py --help

# For headless scraper
pip install playwright
playwright install chromium
```

## Project Structure

```
comp/
├── comp.py                 # CLI entry point
├── src/                    # Core library
│   ├── extractor.py        # Archive parsing
│   ├── exporter.py         # Output formatting
│   ├── models.py           # Data classes
│   ├── logger.py           # Logging system
│   └── cli.py              # Command interface
│
├── 1Off.Console.Script/    # Headless scraper
│   ├── scrape.py           # Scraper CLI
│   ├── auth.py             # Session management
│   └── scraper.py          # Core scraping
│
└── output/                 # Export destination
```

## Usage

### Archive Extraction

```bash
# Extract likes (default)
python comp.py extract <source> -o output.json

# Extract specific data type
python comp.py extract <source> -t likes
python comp.py extract <source> -t tweets

# Output formats
python comp.py extract <source> -o output.json   # JSON
python comp.py extract <source> -o output.md     # Markdown
python comp.py extract <source> -o output.csv    # CSV

# Debug mode
python comp.py -d extract <source>
```

### Headless Scraper

```bash
cd 1Off.Console.Script

# Login (one-time, saves session)
python scrape.py login

# Scrape all bookmarks
python scrape.py scrape

# Options
python scrape.py scrape -o bookmarks.json  # Custom output
python scrape.py scrape --headed           # Watch browser
python scrape.py scrape --limit 100        # Limit count

# Check session status
python scrape.py status
```

## Output Format

All tools output COMP-compatible JSON:

```json
{
  "extracted_at": "2026-01-20T12:00:00.000Z",
  "source": "twitter.com/i/bookmarks",
  "count": 500,
  "tweets": [
    {
      "id": "1234567890",
      "text": "Tweet content...",
      "author": "username",
      "url": "https://twitter.com/username/status/1234567890",
      "created_at": "Wed Jan 20 12:00:00 +0000 2026",
      "media": [],
      "links": [],
      "hashtags": []
    }
  ]
}
```

## Why COMP?

Twitter/X doesn't include bookmarks in data exports. COMP solves this with:

1. **Archive extraction** for likes/tweets (what Twitter does export)
2. **Headless scraper** for bookmarks (what Twitter doesn't export)

Both produce the same JSON format for unified processing.

## Documentation

- [DOX.txt](DOX.txt) - Project status and roadmap
- [DESIGN.md](DESIGN.md) - Technical architecture
- [1Off.Console.Script/README.md](1Off.Console.Script/README.md) - Scraper docs

## License

MIT

## Contributing

PRs welcome. Keep it minimal.
