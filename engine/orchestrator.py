import sqlite3
import os
from dotenv import load_dotenv
from engine.reddit_collector import RedditCollector
from engine.onemg_collector import OneMgCollector

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sentinel.db")


def save_posts(posts, project_id=1):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    saved = 0
    for post in posts:
        try:
            cursor.execute("""
                INSERT INTO raw_posts (project_id, source_type_id, title, body, url, author)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                project_id,
                1,
                post["title"],
                post["body"],
                post["url"],
                "collected"
            ))
            saved += 1
        except Exception as e:
            print(f"❌ Save error: {e}")
    conn.commit()
    conn.close()
    return saved


def run_collection(keywords, project_id=1):
    print(f"\n🚀 Starting collection for keywords: {keywords}")
    print("=" * 50)

    all_posts = []

    # Run Reddit