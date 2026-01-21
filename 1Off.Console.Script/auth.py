"""Authentication and session management for Twitter/X."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, BrowserContext

DEFAULT_SESSION_FILE = Path(__file__).parent / "session.json"


def login(session_file: Path = DEFAULT_SESSION_FILE) -> bool:
    """
    Open headed browser for manual login, save session cookies.

    User completes login (including 2FA), then we save cookies.
    Returns True if login successful and session saved.
    """
    print("[AUTH] Opening browser for login...")
    print("[AUTH] Please log in to Twitter/X. Window will close automatically when done.")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        # Go to login page
        page.goto("https://twitter.com/i/flow/login", wait_until="networkidle")

        # Wait for successful login - detect home timeline or bookmarks access
        print("[AUTH] Waiting for login completion...")
        try:
            # Wait until we're on main twitter page (not login flow)
            page.wait_for_url(
                lambda url: "twitter.com/home" in url or "x.com/home" in url or
                           ("twitter.com" in url and "/flow/" not in url and "/login" not in url),
                timeout=300000  # 5 min timeout for login
            )
            print("[AUTH] Login detected!")

            # Give a moment for cookies to settle
            page.wait_for_timeout(2000)

            # Save cookies
            cookies = context.cookies()
            save_session(cookies, session_file)
            print(f"[AUTH] Session saved to {session_file}")

            browser.close()
            return True

        except Exception as e:
            print(f"[AUTH] Login failed or timed out: {e}")
            browser.close()
            return False


def save_session(cookies: list, session_file: Path = DEFAULT_SESSION_FILE):
    """Save cookies to JSON file."""
    session_file.parent.mkdir(parents=True, exist_ok=True)
    with open(session_file, 'w') as f:
        json.dump(cookies, f, indent=2)


def load_session(context: BrowserContext, session_file: Path = DEFAULT_SESSION_FILE) -> bool:
    """Load cookies into browser context. Returns True if successful."""
    if not session_file.exists():
        print(f"[AUTH] No session file found at {session_file}")
        return False

    try:
        with open(session_file, 'r') as f:
            cookies = json.load(f)
        context.add_cookies(cookies)
        print(f"[AUTH] Loaded {len(cookies)} cookies from session")
        return True
    except Exception as e:
        print(f"[AUTH] Failed to load session: {e}")
        return False


def is_logged_in(page: Page) -> bool:
    """Check if current page shows logged-in state."""
    try:
        # Check for elements that only appear when logged in
        # The bookmark page itself is a good indicator
        page.goto("https://twitter.com/i/bookmarks", wait_until="networkidle", timeout=15000)

        # If we get redirected to login, we're not logged in
        if "/login" in page.url or "/flow/" in page.url:
            return False

        # Look for bookmark-specific content or main nav
        page.wait_for_selector('[data-testid="primaryColumn"]', timeout=5000)
        return True

    except Exception:
        return False


def session_exists(session_file: Path = DEFAULT_SESSION_FILE) -> bool:
    """Check if session file exists."""
    return session_file.exists()
