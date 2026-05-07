"""Backend API tests for Agentic Sentinel pharmacovigilance dashboard."""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://pharma-signal-detect.preview.emergentagent.com").rstrip("/")


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


# -------- Posts --------
class TestPosts:
    def test_get_posts_returns_3_seeded(self, client):
        r = client.get(f"{BASE_URL}/api/posts")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert len(data) == 3
        ids = sorted(p["id"] for p in data)
        assert ids == [1, 2, 3]

    def test_post_fields_complete(self, client):
        r = client.get(f"{BASE_URL}/api/posts")
        for p in r.json():
            for f in ["id", "source", "drug", "original", "translated",
                      "symptoms", "severity", "safety_score", "rule_score",
                      "ai_score", "confidence", "label", "cdsco_matched",
                      "pii_found", "trail"]:
                assert f in p, f"missing {f}"
            assert isinstance(p["trail"], list) and len(p["trail"]) == 6

    def test_post_1_metformin_low_concern(self, client):
        r = client.get(f"{BASE_URL}/api/posts/1")
        assert r.status_code == 200
        d = r.json()
        assert d["drug"] == "Metformin"
        assert d["source"] == "Reddit"
        assert d["label"] == "Low Concern"
        assert d["safety_score"] == 0.38
        assert d["cdsco_matched"] is False

    def test_post_2_combiflam_novel(self, client):
        d = client.get(f"{BASE_URL}/api/posts/2").json()
        assert d["drug"] == "Ibuprofen"
        assert d["brand"] == "Combiflam"
        assert d["source"] == "Quora"
        assert d["label"] == "Novel Signal"
        assert d["safety_score"] == 0.59

    def test_post_3_augmentin_known(self, client):
        d = client.get(f"{BASE_URL}/api/posts/3").json()
        assert d["drug"] == "Amoxicillin"
        assert d["brand"] == "Augmentin"
        assert d["source"] == "1mg"
        assert d["label"] == "Known Signal"
        assert d["safety_score"] == 0.91
        assert d["cdsco_matched"] is True
        assert d["matched_year"] == 2022

    def test_post_not_found(self, client):
        r = client.get(f"{BASE_URL}/api/posts/9999")
        assert r.status_code == 404

    def test_no_mongo_id_leaked(self, client):
        for p in client.get(f"{BASE_URL}/api/posts").json():
            assert "_id" not in p


# -------- Projects --------
class TestProjects:
    def test_get_projects_includes_demo(self, client):
        r = client.get(f"{BASE_URL}/api/projects")
        assert r.status_code == 200
        names = [p["name"] for p in r.json()]
        assert "Demo Project" in names

    def test_create_project_persists(self, client):
        payload = {
            "name": "TEST_Project_API",
            "keywords": ["aspirin", "paracetamol"],
            "sources": ["Reddit"],
        }
        r = client.post(f"{BASE_URL}/api/projects", json=payload)
        assert r.status_code == 200
        created = r.json()
        assert created["name"] == payload["name"]
        assert created["keywords"] == payload["keywords"]
        assert "id" in created

        # GET to verify persistence
        all_p = client.get(f"{BASE_URL}/api/projects").json()
        assert any(p["id"] == created["id"] for p in all_p)


# -------- Source Config --------
class TestSourceConfig:
    def test_source_config_returns_template(self, client):
        payload = {"name": "TestSrc", "url": "https://x.com", "description": "d"}
        r = client.post(f"{BASE_URL}/api/source-config", json=payload)
        assert r.status_code == 200
        cfg = r.json()
        assert cfg["source_name"] == "TestSrc"
        assert cfg["url"] == "https://x.com"
        assert "scraper" in cfg and "selectors" in cfg["scraper"]
        assert "pipeline" in cfg and cfg["pipeline"]["cdsco_validation"] is True
        assert cfg["schedule"] == "every 6 hours"
