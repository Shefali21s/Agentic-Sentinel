import sys, os, json, sqlite3
import streamlit as st
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)
from pipeline.pipeline import run_pipeline

DB_PATH = os.path.join(ROOT, 'data', 'sentinel.db')

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def ensure_tables():
    with get_conn() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            keywords TEXT, sources TEXT, created_at TEXT DEFAULT (datetime('now')));
        CREATE TABLE IF NOT EXISTS processed_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, raw_post_id INTEGER,
            project_id INTEGER, source TEXT, original_content TEXT,
            translated_text TEXT, normalised_text TEXT, drug TEXT,
            symptoms TEXT, severity TEXT, safety_score REAL, rule_score REAL,
            ai_score REAL, confidence REAL, label TEXT, cdsco_matched INTEGER,
            matched_year TEXT, pii_found INTEGER, trail TEXT,
            processed_at TEXT DEFAULT (datetime('now')));
        CREATE TABLE IF NOT EXISTS source_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE,
            base_url TEXT, description TEXT, config_json TEXT,
            created_at TEXT DEFAULT (datetime('now')));
        """)

def load_posts(pid=None):
    with get_conn() as conn:
        q = "SELECT * FROM processed_posts"
        q += (" WHERE project_id=?" if pid else "") + " ORDER BY processed_at DESC"
        return pd.read_sql_query(q, conn, params=([pid] if pid else []))

def load_projects():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
        cols = [d[0] for d in conn.execute("PRAGMA table_info(projects)").fetchall()]
    return [dict(zip(cols, r)) for r in rows]

def load_sources():
    defaults = ['Reddit', '1mg', 'Quora', 'Twitter']
    try:
        with get_conn() as conn:
            extra = [r[0] for r in conn.execute("SELECT name FROM source_types").fetchall()]
        return sorted(set(defaults + extra))
    except Exception:
        return defaults

def save_project(name, keywords, sources):
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO projects (name,keywords,sources) VALUES (?,?,?)",
                           (name, json.dumps(keywords), json.dumps(sources)))
        return cur.lastrowid

def seed_demos(pid):
    with get_conn() as conn:
        n = conn.execute("SELECT COUNT(*) FROM processed_posts WHERE project_id=?",
                         (pid,)).fetchone()[0]
    if n > 0: return
    for demo in [
        {'id': None, 'project_id': pid, 'source': 'reddit',
         'content': 'Taking metformin for 2 months, occasional mild nausea, nothing serious'},
        {'id': None, 'project_id': pid, 'source': 'quora',
         'content': 'Combiflam se nausea aur chakkar aa rahe hain'},
        {'id': None, 'project_id': pid, 'source': '1mg',
         'content': 'Augmentin ke baad rash aur saans lene mein takleef, doctor ke paas jana pada'},
    ]:
        r = run_pipeline(demo)
        with get_conn() as conn:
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

COLOUR = {'Known Signal': '#FF4B4B', 'Novel Signal': '#FFA500', 'Low Concern': '#21C55D'}
ICON   = {'Known Signal': '🔴', 'Novel Signal': '🟠', 'Low Concern': '🟢'}

def main():
    st.set_page_config(page_title='Agentic Sentinel', page_icon='🛡️', layout='wide')
    ensure_tables()

    if 'pid' not in st.session_state: st.session_state.pid = None
    if 'sel' not in st.session_state: st.session_state.sel = None

    with st.sidebar:
        st.title('🛡️ Agentic Sentinel')
        st.caption('Pharmacovigilance Signal Detection')
        st.divider()

        st.subheader('📁 Create Project')
        with st.form('create'):
            pname = st.text_input('Project Name', placeholder='Metformin Watch Q2')
            kw    = st.text_area('Keywords (one per line)', height=80)
            srcs  = st.multiselect('Sources', load_sources(), default=['Reddit', '1mg'])
            if st.form_submit_button('✅ Create', use_container_width=True) and pname:
                pid = save_project(pname, [k.strip() for k in kw.split('\n') if k.strip()], srcs)
                st.session_state.pid = pid
                seed_demos(pid)
                st.rerun()

        st.divider()
        projects = load_projects()
        if projects:
            st.subheader('📂 Select Project')
            pm = {p['name']: p['id'] for p in projects}
            chosen = st.selectbox('', list(pm.keys()), label_visibility='collapsed')
            if st.button('Load', use_container_width=True):
                st.session_state.pid = pm[chosen]
                seed_demos(pm[chosen])
                st.rerun()

        st.divider()
        st.subheader('🤖 Add New Source Type')
        with st.form('add_src'):
            sname = st.text_input('Source Name', placeholder='MedBuddy Forums')
            surl  = st.text_input('Base URL', placeholder='https://medbuddy.in')
            sdesc = st.text_area('Description', height=70)
            if st.form_submit_button('⚡ Generate & Add', use_container_width=True) and sname and surl:
                with st.spinner('Calling Claude API...'):
                    try:
                        from engine.agent_source_builder import generate_source_config
                        cfg = generate_source_config(sname, surl, sdesc)
                    except Exception as e:
                        cfg = {'note': str(e)}
                    with get_conn() as conn:
                        conn.execute("INSERT OR IGNORE INTO source_types (name,base_url,description,config_json) VALUES (?,?,?,?)",
                                     (sname, surl, sdesc, json.dumps(cfg)))
                st.success(f'"{sname}" added!')
                st.json(cfg)
                st.rerun()

    pid = st.session_state.pid
    if pid is None:
        st.title('🛡️ Agentic Sentinel')
        st.info('👈 Create or load a project from the sidebar to begin.')
        return

    df = load_posts(pid)
    pname = next((p['name'] for p in load_projects() if p['id'] == pid), 'Project')
    st.title(f'🛡️ {pname}')
    if df.empty:
        st.warning('No posts yet. Create a project to load demo data.')
        return

    tab1, tab2, tab3, tab4 = st.tabs(['📋 Feed', '🔍 Alert Detail', '📈 Trends', '📊 Signal Summary'])

    with tab1:
        st.subheader('All Collected Posts')
        c1,c2,c3,c4 = st.columns(4)
        c1.metric('Total', len(df))
        c2.metric('🔴 Known', len(df[df['label']=='Known Signal']))
        c3.metric('🟠 Novel', len(df[df['label']=='Novel Signal']))
        c4.metric('🟢 Low',   len(df[df['label']=='Low Concern']))
        st.divider()
        for _, row in df.iterrows():
            label   = row.get('label','Low Concern')
            colour  = COLOUR.get(label,'#888')
            icon    = ICON.get(label,'⚪')
            cols    = st.columns([0.05,0.55,0.18,0.12,0.10])
            cols[0].markdown(f"<span style='font-size:20px'>{icon}</span>", unsafe_allow_html=True)
            cols[1].markdown(f"**{str(row.get('original_content',''))[:110]}...**")
            cols[2].markdown(f"<span style='color:{colour};font-weight:bold'>{label}</span>", unsafe_allow_html=True)
            cols[3].markdown(f"💊 {row.get('drug') or '?'} | 📊 {row.get('safety_score',0):.2f}")
            if cols[4].button('Detail', key=f"d{row['id']}"):
                st.session_state.sel = int(row['id'])
            st.divider()

    with tab2:
        st.subheader('Explainability Trail')
        if st.session_state.sel is None and not df.empty:
            st.session_state.sel = int(df.loc[df['safety_score'].idxmax(), 'id'])
        pm2 = {f"[{r['id']}] {str(r['original_content'])[:55]}...": r['id'] for _, r in df.iterrows()}
        chosen2 = st.selectbox('Select post:', list(pm2.keys()))
        row = df[df['id'] == pm2[chosen2]].iloc[0]
        label   = row.get('label','Low Concern')
        colour  = COLOUR.get(label,'#888')
        st.markdown(
            f"<div style='padding:12px;border-left:5px solid {colour};background:#1e1e1e;border-radius:4px'>"
            f"<b>Original:</b> {row.get('original_content','')}</div>", unsafe_allow_html=True)
        st.markdown('')
        trail = json.loads(row.get('trail') or '[]')
        icons2 = ['🔒','🌐','💊','🔬','📊','🏛️']
        for step in trail:
            i = step.get('step',1)-1
            with st.expander(f"{icons2[i] if i<len(icons2) else '➡️'} Step {step['step']}: {step['name']}", expanded=True):
                st.markdown(f"`{step['detail']}`")
        st.divider()
        st.markdown(
            f"<div style='padding:16px;background:{colour}22;border:2px solid {colour};border-radius:8px;text-align:center'>"
            f"<h2 style='color:{colour}'>{ICON.get(label,'')} {label}</h2>"
            f"<p>Safety Score: <b>{row.get('safety_score',0):.2f}</b> | Confidence: <b>{row.get('confidence',0):.2f}</b></p>"
            + (f"<p>✅ CDSCO Alert matched — {row.get('matched_year','')}</p>" if row.get('cdsco_matched') else '')
            + "</div>", unsafe_allow_html=True)
        if label == 'Known Signal':
            st.error('⚠️ ESCALATE FOR REVIEW — This drug has a prior CDSCO safety alert.')
        elif label == 'Novel Signal':
            st.warning('🔍 FLAG FOR INVESTIGATION — New signal with no prior CDSCO alert.')

    with tab3:
        st.subheader('Drug Mention Trends')
        dc = df['drug'].value_counts().reset_index()
        dc.columns = ['Drug','Mentions']
        dc = dc[dc['Drug'].notna()]
        if not dc.empty:
            st.bar_chart(dc.set_index('Drug')['Mentions'])
        st.divider()
        st.subheader('Safety Score Distribution')
        sd = df[['drug','safety_score','label']].dropna(subset=['drug'])
        if not sd.empty:
            st.dataframe(sd.rename(columns={'drug':'Drug','safety_score':'Score','label':'Label'})
                         .sort_values('Score',ascending=False), use_container_width=True, hide_index=True)

    with tab4:
        st.subheader('Signal Summary by Drug')
        summary = (df.groupby('drug').agg(
            Total=('id','count'),
            Known=('label', lambda x: (x=='Known Signal').sum()),
            Novel=('label', lambda x: (x=='Novel Signal').sum()),
            Low=('label',   lambda x: (x=='Low Concern').sum()),
            Avg_Score=('safety_score','mean'),
        ).reset_index().rename(columns={'drug':'Drug','Avg_Score':'Avg Score'})
         .sort_values('Known',ascending=False))
        st.dataframe(summary, use_container_width=True, hide_index=True)
        st.divider()
        st.subheader('Source Breakdown')
        sc = df['source'].value_counts().reset_index()
        sc.columns = ['Source','Posts']
        st.dataframe(sc, use_container_width=True, hide_index=True)

if __name__ == '__main__':
    main()