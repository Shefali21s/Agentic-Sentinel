# 🛡️ Agentic Sentinel
**Pharmacovigilance Signal Detection from Indian Social Media**

Automatically collects drug-related posts from Reddit, Quora, and 1mg,
runs a 6-step processing pipeline, and surfaces safety signals on a dashboard.

---

## Quick Start

### 1. Clone & enter the folder
```bash
git clone https://github.com/yourname/agentic-sentinel
cd agentic-sentinel
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install libraries
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Set up secrets
```bash
cp .env.example .env
# Open .env and fill in your Reddit + Anthropic API keys
```

### 5. Create the database ← **Run this once**
```bash
python scripts/setup_database.py
```

### 6. Launch the dashboard
```bash
streamlit run dashboard/app.py
```

---

## Project Structure
```
agentic-sentinel/
├── engine/                 # Bucket 2: Data collectors
│   ├── base_collector.py
│   ├── reddit_collector.py
│   ├── quora_collector.py
│   ├── onemg_collector.py
│   ├── orchestrator.py
│   └── agent_source_builder.py  ← Agentic feature (Claude API)
│
├── pipeline/               # Bucket 3: Processing pipeline
│   ├── privacy.py          # Step 1: PII detection
│   ├── translator.py       # Step 2: Hindi→English
│   ├── normaliser.py       # Step 3: Brand→Generic drug names
│   ├── extractor.py        # Step 4: Drug/symptom extraction
│   ├── detector.py         # Step 5: Safety scoring
│   ├── validator.py        # Step 6: CDSCO matching
│   └── pipeline.py         # Connects all 6 steps
│
├── dashboard/
│   └── app.py              # Bucket 4: Streamlit dashboard
│
├── config/
│   ├── settings.py         # Central config + secrets loader
│   └── indian_drugs.py     # Brand→Generic dictionary
│
├── data/
│   └── sentinel.db         # SQLite database (auto-created)
│
├── scripts/
│   └── setup_database.py   # ← Run this first!
│
├── requirements.txt
├── .env.example
└── README.md
```

## The 3 Demo Posts
Pre-loaded into the database for end-to-end testing:

| Post | Content | Expected Label | Score |
|------|---------|----------------|-------|
| 1 | Metformin - mild nausea | 🟢 Low Concern | ~0.25 |
| 2 | Combiflam se chakkar | 🟠 Novel Signal | ~0.62 |
| 3 | Augmentin rash + saans ki takleef | 🔴 Known Signal | ~0.91 |
