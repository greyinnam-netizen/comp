"""Twitter archive data extractor - supports bookmarks, likes, tweets."""
import json
import re
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Union, Literal

from .models import Tweet, BookmarkCollection
from .logger import get_logger, LogContext

log = get_logger("comp.extractor")

# Supported data types and their file names
DATA_TYPES = {
    "bookmarks": "bookmarks.js",
    "likes": "like.js",
    "tweets": "tweets.js",
}


def extract(
    source: Union[str, Path],
    data_type: Literal["bookmarks", "likes", "tweets"] = "likes"
) -> BookmarkCollection:
    """
    Extract data from Twitter archive.

    Args:
        source: Path to archive ZIP, extracted folder, or .js file
        data_type: Type of data to extract (bookmarks, likes, tweets)

    Returns:
        BookmarkCollection with parsed tweets
    """
    source = Path(source)
    log.info(f"Extracting {data_type} from: {source}")

    if source.suffix == '.zip':
        log.debug("Detected ZIP archive")
        return _extract_from_zip(source, data_type)
    elif source.is_dir():
        log.debug("Detected directory")
        return _extract_from_folder(source, data_type)
    elif source.suffix == '.js':
        log.debug("Detected JS file")
        return _extract_from_js(source, data_type)
    else:
        log.error(f"Unsupported source type: {source.suffix}")
        raise ValueError(f"Unsupported source: {source}")


# Alias for backwards compatibility
def extract_bookmarks(source: Union[str, Path]) -> BookmarkCollection:
    """Extract bookmarks (falls back to likes if no bookmarks.js)."""
    source = Path(source)
    try:
        return extract(source, "bookmarks")
    except FileNotFoundError:
        log.info("No bookmarks.js found, trying likes instead")
        return extract(source, "likes")


def _extract_from_zip(zip_path: Path, data_type: str) -> BookmarkCollection:
    """Extract data file from ZIP archive."""
    target_file = DATA_TYPES[data_type]

    with LogContext(log, f"Reading ZIP: {zip_path.name}"):
        with zipfile.ZipFile(zip_path, 'r') as zf:
            all_files = zf.namelist()
            log.debug(f"Archive contains {len(all_files)} files")

            # Find target file in archive
            matches = [f for f in all_files if f.endswith(target_file)]
            if not matches:
                log.warning(f"No {target_file} found - listing available data files")
                data_files = [f for f in all_files if '/data/' in f and f.endswith('.js')]
                for df in data_files[:10]:
                    log.debug(f"  Available: {df}")
                raise FileNotFoundError(f"No {target_file} found in archive")

            log.info(f"Found: {matches[0]}")
            content = zf.read(matches[0]).decode('utf-8')
            return _parse_js_data(content, str(zip_path), data_type)


def _extract_from_folder(folder: Path, data_type: str) -> BookmarkCollection:
    """Extract from extracted archive folder."""
    target_file = DATA_TYPES[data_type]

    # Check common locations
    candidates = [
        folder / 'data' / target_file,
        folder / target_file,
    ]

    for path in candidates:
        if path.exists():
            log.info(f"Found: {path}")
            return _extract_from_js(path, data_type)

    raise FileNotFoundError(f"No {target_file} found in {folder}")


def _extract_from_js(js_path: Path, data_type: str) -> BookmarkCollection:
    """Extract from .js file directly."""
    content = js_path.read_text(encoding='utf-8')
    return _parse_js_data(content, str(js_path), data_type)


def _parse_js_data(content: str, source: str, data_type: str) -> BookmarkCollection:
    """
    Parse Twitter archive JS file content.

    Format: window.YTD.<type>.part0 = [...]
    """
    log.debug(f"Parsing JS content ({len(content)} bytes)")

    # Strip JS variable assignment wrapper
    match = re.search(r'=\s*(\[[\s\S]*\])\s*;?\s*$', content)
    if not match:
        log.error("Failed to parse JS wrapper format")
        raise ValueError("Could not parse JS format")

    json_str = match.group(1)
    data = json.loads(json_str)
    log.info(f"Parsed {len(data)} raw entries")

    tweets = []
    skipped = 0
    for item in data:
        tweet = _parse_item(item, data_type)
        if tweet:
            tweets.append(tweet)
        else:
            skipped += 1

    if skipped:
        log.warning(f"Skipped {skipped} malformed entries")

    log.info(f"Extracted {len(tweets)} tweets")
    return BookmarkCollection(
        source=source,
        tweets=tweets
    )


def _parse_item(item: dict, data_type: str) -> Tweet | None:
    """Parse single item based on data type."""
    # Unwrap nested structure based on type
    # like.js: {"like": {...}}
    # bookmarks.js: {"bookmark": {...}}
    # tweets.js: {"tweet": {...}}
    wrapper_keys = {"likes": "like", "bookmarks": "bookmark", "tweets": "tweet"}
    wrapper = wrapper_keys.get(data_type)

    if wrapper and wrapper in item:
        item = item[wrapper]

    tweet_id = item.get('tweetId') or item.get('id') or item.get('id_str')
    if not tweet_id:
        return None

    # Extract text
    text = (
        item.get('fullText') or
        item.get('full_text') or
        item.get('text') or
        ""
    )

    # Extract URL (like.js has expandedUrl directly)
    url = item.get('expandedUrl') or ""

    # Parse created_at if available
    created_at = None
    if date_str := item.get('created_at'):
        try:
            created_at = datetime.strptime(date_str, "%a %b %d %H:%M:%S %z %Y")
        except ValueError:
            pass

    # Extract from entities if present
    links = []
    media = []
    hashtags = []

    if entities := item.get('entities', {}):
        for u in entities.get('urls', []):
            expanded = u.get('expanded_url') or u.get('url')
            if expanded:
                links.append(expanded)

        for m in entities.get('media', []):
            media_url = m.get('media_url_https') or m.get('media_url')
            if media_url:
                media.append(media_url)

        for tag in entities.get('hashtags', []):
            if tag_text := tag.get('text'):
                hashtags.append(tag_text)

    # Author info
    author = None
    author_id = None
    if user := item.get('user', {}):
        author = user.get('screen_name')
        author_id = user.get('id_str')

    return Tweet(
        id=str(tweet_id),
        text=text,
        author=author,
        author_id=author_id,
        created_at=created_at,
        url=url,
        media=media,
        links=links,
        hashtags=hashtags
    )
