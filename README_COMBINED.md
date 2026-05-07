# Agentic Sentinel - Combined Full Stack Project

This package combines:
- Core AI/ML pharmacovigilance engine
- Processing pipeline
- FastAPI backend
- React frontend dashboard
- Deployment configuration

## Run with Docker

```bash
docker-compose up --build
```

Frontend: http://localhost:3000
Backend: http://localhost:8001

## Manual Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

### Frontend
```bash
cd frontend
yarn install
yarn start
```

### AI/ML Pipeline
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```
