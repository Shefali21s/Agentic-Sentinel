"""
scripts/setup_database.py
Run this ONCE to create your SQLite database with all tables.
Usage: python scripts/setup_database.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sentinel.db")


def create_tables(conn: sqlite3.Connection):
    cursor = conn.cursor()

    # ------------------------------------------------------------------ #
    # TABLE 1: source_types                                                #
    # Stores every source platform (Reddit, Quora, 1mg, + any new ones    #
    # the admin adds via the agentic source builder)                       #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS source_types (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL UNIQUE,
            base_url    TEXT    NOT NULL,
            description TEXT,
            scraper_config  TEXT,   -- JSON blob: selectors, pagination, etc.
                                    -- Filled by Claude in agentic feature
            is_active   INTEGER DEFAULT 1,
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ------------------------------------------------------------------ #
    # TABLE 2: projects                                                    #
    # Each project the admin creates — has its own keywords & source list  #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            keywords    TEXT    NOT NULL,   -- comma-separated: "metformin,side effect"
            created_at  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ------------------------------------------------------------------ #
    # TABLE 3: project_sources                                             #
    # Many-to-many: which source types a project uses, + frequency        #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS project_sources (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id      INTEGER NOT NULL REFERENCES projects(id),
            source_type_id  INTEGER NOT NULL REFERENCES source_types(id),
            frequency       TEXT    DEFAULT 'daily',  -- realtime / daily / weekly
            is_active       INTEGER DEFAULT 1
        )
    """)

    # ------------------------------------------------------------------ #
    # TABLE 4: raw_posts                                                   #
    # Every post collected by the crawlers, untouched                     #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raw_posts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id      INTEGER NOT NULL REFERENCES projects(id),
            source_type_id  INTEGER NOT NULL REFERENCES source_types(id),
            external_id     TEXT,               -- e.g. Reddit post ID
            url             TEXT,
            title           TEXT,
            body            TEXT    NOT NULL,
            author          TEXT,
            collected_at    TEXT    DEFAULT (datetime('now')),
            is_processed    INTEGER DEFAULT 0   -- 0=pending, 1=done
        )
    """)

    # ------------------------------------------------------------------ #
    # TABLE 5: processed_posts                                             #
    # The output of your 6-step pipeline, one row per raw_post            #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS processed_posts (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_post_id         INTEGER NOT NULL UNIQUE REFERENCES raw_posts(id),

            -- Step 1: Privacy
            pii_found           INTEGER DEFAULT 0,  -- 1 if PII was detected
            body_clean          TEXT,               -- text after PII removal

            -- Step 2: Translation
            detected_language   TEXT,               -- 'en', 'hi', 'hinglish'
            body_translated     TEXT,               -- English version

            -- Step 3: Normalisation
            drug_raw            TEXT,               -- "Dolo", "Augmentin"
            drug_normalised     TEXT,               -- "Paracetamol", "Amoxicillin"

            -- Step 4: Extraction
            symptom             TEXT,               -- "rash, breathing difficulty"
            severity            TEXT,               -- mild / moderate / severe

            -- Step 5: Scoring
            rule_triggered      INTEGER DEFAULT 0,  -- 1 if rule fired
            ai_score            REAL,               -- HuggingFace 0.0–1.0
            safety_score        REAL,               -- combined final score
            confidence          REAL,

            -- Step 6: Validation
            cdsco_matched       INTEGER DEFAULT 0,  -- 1 if CDSCO alert found
            cdsco_alert_year    TEXT,
            signal_label        TEXT,               -- Known Signal / Novel Signal / Low Concern

            processed_at        TEXT    DEFAULT (datetime('now'))
        )
    """)

    # ------------------------------------------------------------------ #
    # TABLE 6: cdsco_alerts                                                #
    # Pre-loaded from your CSV — drug names with known government alerts   #
    # ------------------------------------------------------------------ #
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cdsco_alerts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name   TEXT    NOT NULL,
            alert_year  TEXT,
            alert_type  TEXT,
            description TEXT
        )
    """)

    conn.commit()
    print("✅ All 6 tables created successfully.")


def seed_source_types(conn: sqlite3.Connection):
    """Insert the 3 default source types so they're ready for use."""
    cursor = conn.cursor()

    default_sources = [
        ("Reddit",  "https://www.reddit.com", "Indian health subreddits: r/india, r/AskIndia, r/medicine"),
        ("Quora",   "https://www.quora.com",  "Quora health and medicine section"),
        ("1mg",     "https://www.1mg.com",    "1mg drug review and rating pages"),
    ]

    for name, url, desc in default_sources:
        cursor.execute("""
            INSERT OR IGNORE INTO source_types (name, base_url, description)
            VALUES (?, ?, ?)
        """, (name, url, desc))

    conn.commit()
    print("✅ Default source types seeded: Reddit, Quora, 1mg")


def seed_cdsco_alerts(conn: sqlite3.Connection):
    """
    Pre-load a small set of known CDSCO drug alerts.
    In production, replace this with a full CSV import.
    """
    cursor = conn.cursor()

    sample_alerts = [
        ("Amoxicillin",   "2022", "Adverse Reaction", "Reports of severe skin reactions including SJS"),
        ("Metformin",     "2020", "Quality Alert",    "Contamination in certain batches"),
        ("Paracetamol",   "2021", "Dosage Warning",   "Overdose risk in paediatric patients"),
        ("Ibuprofen",     "2019", "Adverse Reaction", "GI bleeding risk with prolonged use"),
        ("Ciprofloxacin", "2023", "Adverse Reaction", "Tendon rupture and CNS effects"),
    ]

    for drug, year, atype, desc in sample_alerts:
        cursor.execute("""
            INSERT OR IGNORE INTO cdsco_alerts (drug_name, alert_year, alert_type, description)
            VALUES (?, ?, ?, ?)
        """, (drug, year, atype, desc))

    conn.commit()
    print("✅ CDSCO sample alerts seeded (5 drugs)")


def seed_demo_raw_posts(conn: sqlite3.Connection):
    """
    Pre-load the 3 demo posts described in the plan.
    These are needed so you can demo the full pipeline on day 1.
    """
    cursor = conn.cursor()

    # First ensure a demo project exists
    cursor.execute("""
        INSERT OR IGNORE INTO projects (id, name, keywords)
        VALUES (1, 'Demo Project', 'metformin,combiflam,augmentin,side effect,rash')
    """)

    # Get source IDs
    cursor.execute("SELECT id FROM source_types WHERE name = 'Reddit'")
    reddit_id = cursor.fetchone()
    reddit_id = reddit_id[0] if reddit_id else 1

    demo_posts = [
        {
            "title": "Metformin experience - 2 months in",
            "body":  "Taking metformin for 2 months, occasional mild nausea, nothing serious. Blood sugar is under control.",
            "note":  "Post 1 — Expected: Low Concern, score ~0.25"
        },
        {
            "title": "Combiflam side effects",
            "body":  "Combiflam se nausea aur chakkar aa rahe hain. Kya yeh normal hai?",
            "note":  "Post 2 — Expected: Novel Signal, score ~0.62"
        },
        {
            "title": "Augmentin reaction - serious",
            "body":  "Augmentin ke baad rash aur saans lene mein takleef, doctor ke paas jana pada. Bahut bura experience tha.",
            "note":  "Post 3 — Expected: Known Signal, CDSCO matched, score ~0.91"
        },
    ]

    for i, post in enumerate(demo_posts, start=1):
        cursor.execute("""
            INSERT OR IGNORE INTO raw_posts
                (id, project_id, source_type_id, external_id, title, body, author)
            VALUES (?, 1, ?, ?, ?, ?, 'demo_user')
        """, (i, reddit_id, f"demo_post_{i}", post["title"], post["body"]))
        print(f"   Seeded: {post['note']}")

    conn.commit()
    print("✅ 3 demo posts seeded into raw_posts")


def main():
    # Make sure data/ directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    print(f"\n🗄️  Setting up database at: {os.path.abspath(DB_PATH)}\n")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    create_tables(conn)
    seed_source_types(conn)
    seed_cdsco_alerts(conn)
    seed_demo_raw_posts(conn)

    conn.close()

    print("\n🎉 Bucket 1 complete! Database is ready.")
    print("   Next step: build engine/base_collector.py (Bucket 2)")


if __name__ == "__main__":
    main()
