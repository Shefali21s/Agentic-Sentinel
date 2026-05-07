import sys, os, json, sqlite3
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from pipeline.pipeline import run_pipeline

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'sentinel.db')

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def ensure_tables(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, keywords TEXT, sources TEXT,
        created_at TEXT DEFAULT (datetime('now')));
    CREATE TABLE IF NOT EXISTS processed_posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        raw_post_id INTEGER, project_id INTEGER, source TEXT,
        original_content TEXT, translated_text TEXT, normalised_text TEXT,
        drug TEXT, symptoms TEXT, severity TEXT,
        safety_score REAL, rule_score REAL, ai_score REAL, confidence REAL,
        label TEXT, cdsco_matched INTEGER, matched_year TEXT,
        pii_found INTEGER, trail TEXT,
        processed_at TEXT DEFAULT (datetime('now')));
    CREATE TABLE IF NOT EXISTS source_types (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE, base_url TEXT, description TEXT,
        config_json TEXT, created_at TEXT DEFAULT (datetime('now')));
    """)

DEMOS = [
    {'id': None, 'source': 'reddit',
     'content': 'Taking metformin for 2 months, occasional mild nausea, nothing serious'},
    {'id': None, 'source': 'quora',
     'content': 'Combiflam se nausea aur chakkar aa rahe hain'},
    {'id': None, 'source': '1mg',
     'content': 'Augmentin ke baad rash aur saans lene mein takleef, doctor ke paas jana pada'},
]

def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_conn()
    ensure_tables(conn)
    cur = conn.execute(
        "INSERT INTO projects (name, keywords, sources) VALUES (?,?,?)",
        ('Demo Project', json.dumps(['metformin','augmentin','combiflam']),
         json.dumps(['Reddit','Quora','1mg'])))
    pid = cur.lastrowid
    conn.commit()

    icons = {'Known Signal': '🔴', 'Novel Signal': '🟠', 'Low Concern': '🟢'}
    for demo in DEMOS:
        r = run_pipeline(demo)
        conn.execute("""INSERT INTO processed_posts
            (raw_post_id,project_id,source,original_content,translated_text,
             normalised_text,drug,symptoms,severity,safety_score,rule_score,
             ai_score,confidence,label,cdsco_matched,matched_year,pii_found,trail)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (None, pid, r.get('source'), r.get('content'), r.get('translated_text'),
             r.get('normalised_text'), r.get('drug'), json.dumps(r.get('symptoms',[])),
             r.get('severity'), r.get('safety_score'), r.get('rule_score'),
             r.get('ai_score'), r.get('confidence'), r.get('label'),
             int(r.get('cdsco_matched', False)), r.get('matched_year'),
             int(r.get('pii_found', False)), json.dumps(r.get('trail',[]))))
        conn.commit()
        print(f"{icons.get(r['label'],'⚪')} {r['label']} | Score: {r['safety_score']:.2f} | {r['content'][:50]}...")
    print('\n✅ Done! Run: streamlit run dashboard/app.py')

if __name__ == '__main__':
    main()