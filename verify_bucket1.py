import sqlite3

conn = sqlite3.connect('data/sentinel.db')
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print('Tables:', tables)

cur.execute('SELECT COUNT(*) FROM raw_posts')
print('Demo posts:', cur.fetchone()[0])

cur.execute('SELECT COUNT(*) FROM cdsco_alerts')
print('CDSCO alerts:', cur.fetchone()[0])

cur.execute('SELECT COUNT(*) FROM source_types')
print('Sources:', cur.fetchone()[0])

conn.close()
print('\nBucket 1 verified!')
