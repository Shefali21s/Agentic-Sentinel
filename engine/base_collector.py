from abc import ABC, abstractmethod
from datetime import datetime

class BaseCollector(ABC):
    
    def __init__(self, source_name):
        self.source_name = source_name

    @abstractmethod
    def collect(self, keywords, max_posts=50):
        """
        Every collector must implement this.
        Returns a list of dicts like:
        {
            "source": "Reddit",
            "title": "...",
            "body": "...",
            "url": "..."
        }
        """
        pass

    def make_post(self, title, body, url):
        """Helper to create a standard post dict"""
        return {
            "source": self.source_name,
            "title": title,
            "body": body,
            "url": url,
            "collected_at": datetime.now().isoformat()
        }