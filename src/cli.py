"""COMP CLI - Twitter Bookmark Compiler."""
import argparse
import sys
from pathlib import Path

from .extractor import extract, extract_bookmarks
from .logger import setup_logger, get_logger, DEFAULT_LOG_FILE
from . import exporter

log = get_logger("comp.cli")


def main():
    parser = argparse.ArgumentParser(
        prog='comp',
        description='Twitter Bookmark & News Aggregation Compiler'
    )

    # Global logging options
    parser.add_argument('-d', '--debug', action='store_true',
                        help='Enable debug output')
    parser.add_argument('--log-file', type=Path, default=None,
                        help=f'Log to file (default: {DEFAULT_LOG_FILE})')
    parser.add_argument('-q', '--quiet', action='store_true',
                        help='Suppress non-error output')

    subparsers = parser.add_subparsers(dest='command', required=True)

    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract data from Twitter archive')
    extract_parser.add_argument('source', help='Archive ZIP, folder, or .js file path')
    extract_parser.add_argument('-t', '--type', choices=['bookmarks', 'likes', 'tweets'],
                                default='likes', help='Data type to extract (default: likes)')
    extract_parser.add_argument('-o', '--output', default='output.json', help='Output file')
    extract_parser.add_argument('-f', '--format', choices=['json', 'md', 'csv'], default='json',
                                help='Output format (default: json)')

    # Info command
    info_parser = subparsers.add_parser('info', help='Show info about archive data')
    info_parser.add_argument('source', help='Archive or .js file')
    info_parser.add_argument('-t', '--type', choices=['bookmarks', 'likes', 'tweets'],
                             default='likes', help='Data type to inspect (default: likes)')

    args = parser.parse_args()

    # Configure logging based on flags
    import logging
    level = logging.WARNING if args.quiet else logging.INFO
    setup_logger("comp", level=level, log_file=args.log_file, debug=args.debug)

    log.debug(f"CLI args: {args}")

    if args.command == 'extract':
        cmd_extract(args)
    elif args.command == 'info':
        cmd_info(args)


def cmd_extract(args):
    """Handle extract command."""
    source = Path(args.source)
    if not source.exists():
        log.error(f"Source not found: {source}")
        sys.exit(1)

    log.info(f"Extracting {args.type} from: {source}")

    try:
        collection = extract(source, args.type)
    except Exception as e:
        log.error(f"Extraction failed: {e}")
        sys.exit(1)

    log.info(f"Found {collection.count} items")

    # Export based on format
    output = Path(args.output)
    fmt = args.format

    # Auto-detect format from extension
    if output.suffix == '.md':
        fmt = 'md'
    elif output.suffix == '.csv':
        fmt = 'csv'

    log.debug(f"Exporting to {fmt} format")

    if fmt == 'json':
        exporter.to_json(collection, output)
    elif fmt == 'md':
        exporter.to_markdown(collection, output)
    elif fmt == 'csv':
        exporter.to_csv(collection, output)

    log.info(f"Exported to: {output}")


def cmd_info(args):
    """Handle info command."""
    source = Path(args.source)
    if not source.exists():
        log.error(f"Source not found: {source}")
        sys.exit(1)

    try:
        collection = extract(source, args.type)
    except Exception as e:
        log.error(f"Failed to read source: {e}")
        sys.exit(1)

    # Output info to stdout
    print(f"Source: {collection.source}")
    print(f"Type: {args.type}")
    print(f"Extracted: {collection.extracted_at}")
    print(f"Total items: {collection.count}")

    if collection.tweets:
        with_author = sum(1 for t in collection.tweets if t.author)
        with_media = sum(1 for t in collection.tweets if t.media)
        with_links = sum(1 for t in collection.tweets if t.links)
        with_url = sum(1 for t in collection.tweets if t.url)

        print(f"With author: {with_author}")
        print(f"With URL: {with_url}")
        print(f"With media: {with_media}")
        print(f"With links: {with_links}")

        # Top hashtags
        from collections import Counter
        all_tags = []
        for t in collection.tweets:
            all_tags.extend(t.hashtags)
        if all_tags:
            top_tags = Counter(all_tags).most_common(10)
            print(f"Top hashtags: {', '.join(f'#{t[0]}({t[1]})' for t in top_tags)}")

        # Sample (handle unicode for Windows console)
        print(f"\nFirst 3 items:")
        for t in collection.tweets[:3]:
            preview = t.text[:80].replace('\n', ' ')
            try:
                print(f"  [{t.id}] {preview}...")
            except UnicodeEncodeError:
                safe = preview.encode('ascii', 'replace').decode('ascii')
                print(f"  [{t.id}] {safe}...")


if __name__ == '__main__':
    main()
