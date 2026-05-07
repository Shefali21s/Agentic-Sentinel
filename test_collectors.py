from engine.reddit_collector import RedditCollector
from engine.onemg_collector import OneMgCollector
from engine.orchestrator import save_posts
import sqlite3

print("Testing Reddit...")
r = RedditCollector()
posts = r.collect(["metformin"])
print(f"Reddit posts: {len(posts)}")
for p in posts:
    print(" -", p["title"])

print("\nTesting 1mg...")
o = OneMgCollector()
posts2 = o.collect(["metformin"])
print(f"1mg posts: {len(posts2)}")

print("\nTesting save...")
all_posts = posts + posts2
print(f"Total to save: {len(all_posts)}")
saved = save_posts(all_posts, project_id=1)
print(f"Saved: {saved}")

print("\nChecking database...")
conn = sqlite3.connect('data/sentinel.db')
c = conn.cursor()
c.execute('SELECT COUNT(*) FROM raw_posts')
print('Total posts in DB:', c.fetchone()[0])
c.execute('SELECT source_type_id, title FROM raw_posts LIMIT 10')
for row in c.fetchall():
    print(row)
conn.close()