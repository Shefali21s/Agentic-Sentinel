import sqlite3

conn = sqlite3.connect('data/sentinel.db')
c = conn.cursor()

c.execute('SELECT COUNT(*) FROM raw_posts')
count = c.fetchone()[0]

c.execute('SELECT DISTINCT source_type_id FROM raw_posts')
sources = c.fetchall()

conn.close()

print(f'Total posts: {count}')
print(f'Sources: {sources}')

if count >= 3:
    print('Bucket 2 DONE ✅ — Move to Bucket 3')