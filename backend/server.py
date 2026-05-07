from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="Agentic Sentinel API")
api_router = APIRouter(prefix="/api")


# -------------------- Models --------------------
class TrailStep(BaseModel):
    step: int
    name: str
    detail: str


class Post(BaseModel):
    id: int
    source: str
    drug: str
    brand: Optional[str] = None
    original: str
    translated: str
    symptoms: List[str]
    severity: str
    safety_score: float
    rule_score: float
    ai_score: float
    confidence: float
    label: str
    cdsco_matched: bool
    matched_year: Optional[int] = None
    pii_found: bool
    trail: List[TrailStep]


class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    keywords: List[str]
    sources: List[str]
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ProjectCreate(BaseModel):
    name: str
    keywords: List[str]
    sources: List[str]


class SourceCreate(BaseModel):
    name: str
    url: str
    description: str


# -------------------- Mock Data --------------------
MOCK_POSTS = [
    {
        "id": 1,
        "source": "Reddit",
        "drug": "Metformin",
        "brand": None,
        "original": "Taking metformin for 2 months, occasional mild nausea, nothing serious",
        "translated": "Taking metformin for 2 months, occasional mild nausea, nothing serious",
        "symptoms": ["mild nausea"],
        "severity": "mild",
        "safety_score": 0.38,
        "rule_score": 0.32,
        "ai_score": 0.46,
        "confidence": 0.86,
        "label": "Low Concern",
        "cdsco_matched": False,
        "matched_year": None,
        "pii_found": False,
        "trail": [
            {"step": 1, "name": "Privacy", "detail": "No PII detected"},
            {"step": 2, "name": "Translate", "detail": "Already in English"},
            {"step": 3, "name": "Normalise", "detail": "No brand name detected"},
            {"step": 4, "name": "Extract", "detail": "Drug: Metformin | Symptoms: ['mild nausea'] | Severity: mild"},
            {"step": 5, "name": "Score", "detail": "Rule: 0.32 | AI: 0.46 | Final: 0.38"},
            {"step": 6, "name": "CDSCO Validate", "detail": "No CDSCO alert match"},
        ],
    },
    {
        "id": 2,
        "source": "Quora",
        "drug": "Ibuprofen",
        "brand": "Combiflam",
        "original": "Combiflam se nausea aur chakkar aa rahe hain",
        "translated": "Combiflam causing nausea and dizziness",
        "symptoms": ["nausea", "dizziness"],
        "severity": "moderate",
        "safety_score": 0.59,
        "rule_score": 0.61,
        "ai_score": 0.55,
        "confidence": 0.94,
        "label": "Novel Signal",
        "cdsco_matched": False,
        "matched_year": None,
        "pii_found": False,
        "trail": [
            {"step": 1, "name": "Privacy", "detail": "No PII detected"},
            {"step": 2, "name": "Translate", "detail": "Translated from hinglish: Combiflam causing nausea and dizziness"},
            {"step": 3, "name": "Normalise", "detail": "Brand 'Combiflam' → Generic 'Ibuprofen'"},
            {"step": 4, "name": "Extract", "detail": "Drug: Ibuprofen | Symptoms: ['nausea','dizziness'] | Severity: moderate"},
            {"step": 5, "name": "Score", "detail": "Rule: 0.61 | AI: 0.55 | Final: 0.59"},
            {"step": 6, "name": "CDSCO Validate", "detail": "No CDSCO alert match — Novel Signal flagged"},
        ],
    },
    {
        "id": 3,
        "source": "1mg",
        "drug": "Amoxicillin",
        "brand": "Augmentin",
        "original": "Augmentin ke baad rash aur saans lene mein takleef, doctor ke paas jana pada",
        "translated": "After Augmentin, rash and breathing difficulty, had to visit doctor",
        "symptoms": ["rash", "difficulty breathing"],
        "severity": "severe",
        "safety_score": 0.91,
        "rule_score": 0.89,
        "ai_score": 0.94,
        "confidence": 0.95,
        "label": "Known Signal",
        "cdsco_matched": True,
        "matched_year": 2022,
        "pii_found": False,
        "trail": [
            {"step": 1, "name": "Privacy", "detail": "No PII detected"},
            {"step": 2, "name": "Translate", "detail": "Translated from hinglish: After Augmentin rash and breathing difficulty had to visit doctor"},
            {"step": 3, "name": "Normalise", "detail": "Brand 'Augmentin' → Generic 'Amoxicillin'"},
            {"step": 4, "name": "Extract", "detail": "Drug: Amoxicillin | Symptoms: ['rash','difficulty breathing'] | Severity: severe"},
            {"step": 5, "name": "Score", "detail": "Rule: 0.89 | AI: 0.94 | Final: 0.91"},
            {"step": 6, "name": "CDSCO Validate", "detail": "CDSCO match found (2022) — Anaphylaxis and severe skin reactions reported"},
        ],
    },
]

DEMO_PROJECT = {
    "id": "demo-project",
    "name": "Demo Project",
    "keywords": ["metformin", "augmentin", "combiflam"],
    "sources": ["Reddit", "Quora", "1mg"],
    "created_at": datetime.now(timezone.utc).isoformat(),
}


# -------------------- Routes --------------------
@api_router.get("/")
async def root():
    return {"message": "Agentic Sentinel API", "version": "1.0"}


@api_router.get("/posts", response_model=List[Post])
async def get_posts():
    posts = await db.posts.find({}, {"_id": 0}).to_list(1000)
    return posts


@api_router.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: int):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@api_router.get("/projects", response_model=List[Project])
async def get_projects():
    projects = await db.projects.find({}, {"_id": 0}).to_list(1000)
    return projects


@api_router.post("/projects", response_model=Project)
async def create_project(input: ProjectCreate):
    project = Project(**input.model_dump())
    doc = project.model_dump()
    await db.projects.insert_one(doc)
    return project


@api_router.post("/sources")
async def add_source(input: SourceCreate):
    source_id = str(uuid.uuid4())
    doc = {
        "id": source_id,
        **input.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.sources.insert_one(doc)
    return {"id": source_id, **input.model_dump()}


@api_router.post("/source-config")
async def generate_source_config(input: SourceCreate):
    """Returns a hardcoded JSON config template for the new source."""
    config = {
        "source_name": input.name,
        "url": input.url,
        "description": input.description,
        "scraper": {
            "type": "html",
            "selectors": {
                "post_container": "div.post",
                "post_title": "h2.title",
                "post_body": "div.content",
                "post_author": "span.author",
                "post_timestamp": "time.posted-at",
            },
            "rate_limit_ms": 1500,
            "user_agent": "AgenticSentinelBot/1.0",
        },
        "pipeline": {
            "language_detection": True,
            "translation": "auto",
            "pii_removal": True,
            "drug_normalisation": True,
            "cdsco_validation": True,
        },
        "schedule": "every 6 hours",
    }
    return config


# -------------------- Seeding --------------------
@app.on_event("startup")
async def seed_data():
    # Seed posts
    existing_posts = await db.posts.count_documents({})
    if existing_posts == 0:
        await db.posts.insert_many([dict(p) for p in MOCK_POSTS])
        logger.info("Seeded mock posts")

    # Seed demo project
    existing_demo = await db.projects.find_one({"id": "demo-project"})
    if not existing_demo:
        await db.projects.insert_one(dict(DEMO_PROJECT))
        logger.info("Seeded demo project")


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
