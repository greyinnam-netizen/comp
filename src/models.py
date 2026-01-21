"""Data models for COMP."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Tweet:
    """Normalized tweet representation."""
    id: str
    text: str
    author: Optional[str] = None
    author_id: Optional[str] = None
    created_at: Optional[datetime] = None
    url: str = ""
    media: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)

    def __post_init__(self):
        # Build URL if not provided
        if not self.url and self.author and self.id:
            self.url = f"https://twitter.com/{self.author}/status/{self.id}"
        elif not self.url and self.id:
            self.url = f"https://twitter.com/i/web/status/{self.id}"


@dataclass
class BookmarkCollection:
    """Collection of extracted bookmarks."""
    extracted_at: datetime = field(default_factory=datetime.now)
    source: str = ""
    tweets: list[Tweet] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.tweets)

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "extracted_at": self.extracted_at.isoformat(),
            "source": self.source,
            "count": self.count,
            "tweets": [
                {
                    "id": t.id,
                    "text": t.text,
                    "author": t.author,
                    "url": t.url,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "media": t.media,
                    "links": t.links,
                    "hashtags": t.hashtags
                }
                for t in self.tweets
            ]
        }
