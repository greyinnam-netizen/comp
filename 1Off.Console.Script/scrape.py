#!/usr/bin/env python3
"""
COMP Headless Bookmark Scraper

Usage:
    python scrape.py login              # Login and save session (one-time)
    python scrape.py scrape             # Scrape bookmarks (headless)
    python scrape.py scrape --headed    # Watch it run
    python scrape.py scrape -o out.json # Custom output file
"""
import argparse
import json
import sys
from pathlib import Path

from auth import login, session_exists, DEFAULT_SESSION_FILE
from scraper import scrape_bookmarks


def main():
    parser = argparse.ArgumentParser(
        prog="scrape",
        description="COMP Headless Bookmark Scraper for Twitter/X"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Login command
    login_parser = subparsers.add_parser("login", help="Login and save session")
    login_parser.add_argument(
        "--session", type=Path, default=DEFAULT_SESSION_FILE,
        help="Session file path"
    )

    # Scrape command
    scrape_parser = subparsers.add_parser("scrape", help="Scrape bookmarks")
    scrape_parser.add_argument(
        "-o", "--output", type=Path, default=Path("bookmarks.json"),
        help="Output JSON file (default: bookmarks.json)"
    )
    scrape_parser.add_argument(
        "--headed", action="store_true",
        help="Run in headed mode (visible browser)"
    )
    scrape_parser.add_argument(
        "--limit", type=int, default=0,
        help="Max bookmarks to capture (0 = unlimited)"
    )
    scrape_parser.add_argument(
        "--session", type=Path, default=DEFAULT_SESSION_FILE,
        help="Session file path"
    )

    # Status command
    status_parser = subparsers.add_parser("status", help="Check session status")

    args = parser.parse_args()

    if args.command == "login":
        cmd_login(args)
    elif args.command == "scrape":
        cmd_scrape(args)
    elif args.command == "status":
        cmd_status(args)


def cmd_login(args):
    """Handle login command."""
    print("=" * 50)
    print("COMP Bookmark Scraper - Login")
    print("=" * 50)
    print()
    print("A browser window will open.")
    print("Log in to Twitter/X (including 2FA if needed).")
    print("The window will close automatically when done.")
    print()

    success = login(args.session)

    if success:
        print()
        print("Login successful! You can now run:")
        print("  python scrape.py scrape")
    else:
        print()
        print("Login failed. Please try again.")
        sys.exit(1)


def cmd_scrape(args):
    """Handle scrape command."""
    print("=" * 50)
    print("COMP Bookmark Scraper - Scrape")
    print("=" * 50)

    # Check session exists
    if not session_exists(args.session):
        print()
        print("No session found. Please run:")
        print("  python scrape.py login")
        sys.exit(1)

    # Run scraper
    headless = not args.headed
    result = scrape_bookmarks(
        headless=headless,
        limit=args.limit,
        session_file=args.session
    )

    if result is None:
        print("Scraping failed.")
        sys.exit(1)

    # Save output
    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print()
    print("=" * 50)
    print(f"Scraped {result['count']} bookmarks")
    print(f"Saved to: {output_path}")
    print("=" * 50)


def cmd_status(args):
    """Handle status command."""
    print("=" * 50)
    print("COMP Bookmark Scraper - Status")
    print("=" * 50)
    print()

    if session_exists():
        print(f"Session file: {DEFAULT_SESSION_FILE}")
        print("Status: EXISTS")
        print()
        print("Ready to scrape. Run:")
        print("  python scrape.py scrape")
    else:
        print("Status: NO SESSION")
        print()
        print("Please login first:")
        print("  python scrape.py login")


if __name__ == "__main__":
    main()
