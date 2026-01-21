# COMP - Twitter Bookmark & News Aggregation Compiler

## Overview
Minimalist tool to extract, organize, and compile Twitter bookmarks from archive exports into useful collections.

## Goals
- Extract bookmarks from Twitter data archives
- Parse and normalize tweet data
- Categorize and tag content
- Export to clean, readable formats

## Architecture

```
[Twitter Archive ZIP]
        |
        v
[Archive Extractor] --> [Raw JSON] --> [Logger]
        |                                  |
        v                                  v
[Bookmark Parser] --> [Normalized Tweets] [logs/comp_YYYYMMDD.log]
        |
        v
[Categorizer] --> [Tagged Collections]
        |
        v
[Exporter] --> [MD/JSON/HTML Output]
```

## Logging System

### Design
- Centralized logger module (`src/logger.py`)
- Hierarchical loggers: `comp`, `comp.cli`, `comp.extractor`
- Console + optional file output
- LogContext for timed operations

### Log Levels
| Level   | Usage                              |
|---------|-------------------------------------|
| DEBUG   | Detailed trace, file counts, parsing steps |
| INFO    | Progress milestones, counts, paths  |
| WARNING | Skipped items, missing optional data |
| ERROR   | Failures, exceptions                |

### CLI Flags
```
-d, --debug      Enable verbose debug output
-q, --quiet      Suppress non-error output
--log-file PATH  Write logs to file
```

### Log Format
```
2026-01-20 12:30:45 [INFO] comp.extractor: Extracted 150 tweets
2026-01-20 12:30:45 [DEBUG] comp.extractor:84: Parsing JS content (52341 bytes)
```

## Twitter Archive Structure
```
twitter-archive/
├── data/
│   ├── bookmarks.js          # Target file (if exists)
│   ├── tweets.js
│   ├── like.js
│   └── ...
└── assets/
```

## Data Models

### Tweet (Normalized)
```python
@dataclass
class Tweet:
    id: str
    text: str
    author: str
    created_at: datetime
    url: str
    media: list[str]
    links: list[str]
    hashtags: list[str]
```

### Bookmark Collection
```python
@dataclass
class BookmarkCollection:
    extracted_at: datetime
    count: int
    tweets: list[Tweet]
```

## File Structure
```
Comps/
├── DESIGN.md           # This file
├── DOX.txt             # Supreme project document
├── comp.py             # Entry point
├── src/
│   ├── __init__.py
│   ├── logger.py       # Centralized logging
│   ├── extractor.py    # Archive extraction
│   ├── models.py       # Data classes
│   ├── exporter.py     # Output formatting
│   └── cli.py          # Command line interface
├── logs/               # Log output directory
├── output/             # Compiled results
└── tests/
```

## Usage
```bash
# Basic extraction
python comp.py extract archive.zip -o bookmarks.json

# With debug logging
python comp.py -d extract archive.zip -o bookmarks.json

# Log to file
python comp.py --log-file logs/run.log extract archive.zip

# Quiet mode (errors only)
python comp.py -q extract archive.zip
```

## Status
- [x] Phase 1: Archive extraction
- [x] Logging system
- [ ] Phase 2: Content categorization
- [ ] Phase 3: Export formats (JSON/MD/CSV done)
- [ ] Phase 4: News aggregation features
