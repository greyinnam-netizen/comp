"""Export bookmark collections to various formats."""
import json
from pathlib import Path
from typing import Union

from .models import BookmarkCollection


def to_json(collection: BookmarkCollection, path: Union[str, Path]) -> Path:
    """Export collection to JSON file."""
    path = Path(path)
    data = collection.to_dict()
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    return path


def to_markdown(collection: BookmarkCollection, path: Union[str, Path]) -> Path:
    """Export collection to Markdown file."""
    path = Path(path)

    lines = [
        f"# Twitter Bookmarks",
        f"",
        f"**Extracted:** {collection.extracted_at.strftime('%Y-%m-%d %H:%M')}",
        f"**Count:** {collection.count}",
        f"**Source:** `{collection.source}`",
        f"",
        "---",
        ""
    ]

    for i, tweet in enumerate(collection.tweets, 1):
        lines.append(f"## {i}. Tweet {tweet.id}")
        lines.append("")

        if tweet.author:
            lines.append(f"**Author:** @{tweet.author}")

        if tweet.created_at:
            lines.append(f"**Date:** {tweet.created_at.strftime('%Y-%m-%d')}")

        lines.append(f"**Link:** {tweet.url}")
        lines.append("")

        # Quote the tweet text
        for text_line in tweet.text.split('\n'):
            lines.append(f"> {text_line}")
        lines.append("")

        if tweet.hashtags:
            lines.append(f"**Tags:** {', '.join('#' + t for t in tweet.hashtags)}")

        if tweet.links:
            lines.append(f"**Links:** {', '.join(tweet.links)}")

        lines.append("")
        lines.append("---")
        lines.append("")

    path.write_text('\n'.join(lines), encoding='utf-8')
    return path


def to_csv(collection: BookmarkCollection, path: Union[str, Path]) -> Path:
    """Export collection to CSV file."""
    import csv
    path = Path(path)

    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'author', 'date', 'text', 'url', 'hashtags', 'links'])

        for tweet in collection.tweets:
            writer.writerow([
                tweet.id,
                tweet.author or '',
                tweet.created_at.isoformat() if tweet.created_at else '',
                tweet.text,
                tweet.url,
                ';'.join(tweet.hashtags),
                ';'.join(tweet.links)
            ])

    return path
