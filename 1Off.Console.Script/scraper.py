"""Headless bookmark scraper for Twitter/X."""
import json
import random
import time
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, Response

from auth import load_session, is_logged_in, DEFAULT_SESSION_FILE


class BookmarkScraper:
    """Scrapes bookmarks from Twitter/X using headless browser."""

    def __init__(self, headless: bool = True, session_file: Path = DEFAULT_SESSION_FILE):
        self.headless = headless
        self.session_file = session_file
        self.bookmarks = {}  # id -> bookmark dict
        self.scroll_count = 0
        self.no_new_count = 0

    def scrape(self, limit: int = 0) -> dict:
        """
        Scrape bookmarks. Returns COMP-compatible dict.

        Args:
            limit: Max bookmarks to capture (0 = unlimited)
        """
        print(f"[SCRAPER] Starting {'headless' if self.headless else 'headed'} scrape...")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context(
                viewport={"width": 1280, "height": 900},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )

            # Load saved session
            if not load_session(context, self.session_file):
                print("[SCRAPER] No session found. Run 'python scrape.py login' first.")
                browser.close()
                return None

            page = context.new_page()

            # Setup network interception
            page.on("response", self._handle_response)

            # Verify login
            print("[SCRAPER] Verifying session...")
            if not is_logged_in(page):
                print("[SCRAPER] Session expired. Run 'python scrape.py login' again.")
                browser.close()
                return None

            print("[SCRAPER] Session valid. Starting capture...")
            print("[SCRAPER] Scrolling through bookmarks...")

            # Scroll and capture
            self._scroll_until_done(page, limit)

            browser.close()

        # Build output
        return self._build_output()

    def _handle_response(self, response: Response):
        """Intercept and process bookmark API responses."""
        url = response.url
        if "/Bookmarks" not in url:
            return

        try:
            data = response.json()
            self._parse_bookmark_response(data)
        except Exception:
            pass

    def _parse_bookmark_response(self, data: dict):
        """Parse GraphQL bookmark response."""
        try:
            instructions = (
                data.get("data", {})
                .get("bookmark_timeline_v2", {})
                .get("timeline", {})
                .get("instructions", [])
            )

            if not instructions:
                # Try alternate path
                instructions = (
                    data.get("data", {})
                    .get("bookmark_timeline", {})
                    .get("timeline", {})
                    .get("instructions", [])
                )

            for instruction in instructions:
                entries = instruction.get("entries", [])
                for entry in entries:
                    tweet = self._extract_tweet(entry)
                    if tweet and tweet["id"] not in self.bookmarks:
                        self.bookmarks[tweet["id"]] = tweet

            print(f"[SCRAPER] Captured: {len(self.bookmarks)} bookmarks", end="\r")

        except Exception as e:
            pass

    def _extract_tweet(self, entry: dict) -> dict | None:
        """Extract tweet data from timeline entry."""
        try:
            content = (
                entry.get("content", {})
                .get("itemContent", {})
                .get("tweet_results", {})
                .get("result", {})
            )

            # Handle wrapped tweet
            if "tweet" in content:
                content = content["tweet"]

            legacy = content.get("legacy", {})
            if not legacy:
                return None

            # User info
            user = (
                content.get("core", {})
                .get("user_results", {})
                .get("result", {})
                .get("legacy", {})
            )

            tweet_id = legacy.get("id_str") or content.get("rest_id")
            if not tweet_id:
                return None

            return {
                "id": tweet_id,
                "text": legacy.get("full_text", ""),
                "author": user.get("screen_name"),
                "author_name": user.get("name"),
                "author_id": user.get("id_str"),
                "created_at": legacy.get("created_at"),
                "url": f"https://twitter.com/{user.get('screen_name', 'i')}/status/{tweet_id}",
                "retweet_count": legacy.get("retweet_count", 0),
                "favorite_count": legacy.get("favorite_count", 0),
                "media": self._extract_media(legacy),
                "links": self._extract_links(legacy),
                "hashtags": self._extract_hashtags(legacy)
            }

        except Exception:
            return None

    def _extract_media(self, legacy: dict) -> list:
        media = legacy.get("extended_entities", {}).get("media", [])
        if not media:
            media = legacy.get("entities", {}).get("media", [])
        return [m.get("media_url_https") for m in media if m.get("media_url_https")]

    def _extract_links(self, legacy: dict) -> list:
        urls = legacy.get("entities", {}).get("urls", [])
        return [u.get("expanded_url") for u in urls if u.get("expanded_url")]

    def _extract_hashtags(self, legacy: dict) -> list:
        tags = legacy.get("entities", {}).get("hashtags", [])
        return [t.get("text") for t in tags if t.get("text")]

    def _scroll_until_done(self, page: Page, limit: int):
        """Scroll through bookmarks until end or limit reached."""
        prev_count = 0
        self.no_new_count = 0
        max_no_new = 5  # Stop after 5 scrolls with no new content

        while True:
            # Check limit
            if limit > 0 and len(self.bookmarks) >= limit:
                print(f"\n[SCRAPER] Reached limit of {limit} bookmarks")
                break

            # Scroll down
            page.evaluate("window.scrollBy(0, window.innerHeight * 2)")
            self.scroll_count += 1

            # Random delay to avoid detection
            delay = random.uniform(1.5, 3.0)
            time.sleep(delay)

            # Check if new content loaded
            current_count = len(self.bookmarks)
            if current_count == prev_count:
                self.no_new_count += 1
                if self.no_new_count >= max_no_new:
                    print(f"\n[SCRAPER] No new content after {max_no_new} scrolls. Done.")
                    break
            else:
                self.no_new_count = 0
                prev_count = current_count

            # Progress update
            print(f"[SCRAPER] Captured: {len(self.bookmarks)} | Scrolls: {self.scroll_count}", end="\r")

    def _build_output(self) -> dict:
        """Build COMP-compatible output dict."""
        return {
            "extracted_at": datetime.now().isoformat(),
            "source": "twitter.com/i/bookmarks (headless)",
            "count": len(self.bookmarks),
            "tweets": list(self.bookmarks.values())
        }


def scrape_bookmarks(
    headless: bool = True,
    limit: int = 0,
    session_file: Path = DEFAULT_SESSION_FILE
) -> dict:
    """Convenience function to scrape bookmarks."""
    scraper = BookmarkScraper(headless=headless, session_file=session_file)
    return scraper.scrape(limit=limit)
