import os
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.init_db import init_db

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    init_db()

def test_api_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "HEALTHY"

def test_scenario_1_crop_protection_promotion():
    """
    Scenario 1: Crop Protection product video for pest/disease solution (Bayer Solomon).
    """
    form_data = {
        "prompt": "Create 20-second product video for chilli thrips and aphids solution.",
        "product_name": "Bayer Solomon",
        "category": "Crop Protection",
        "duration_seconds": "20",
        "target_audience": "Farmers",
        "tone": "Farmer Advisory",
        "language": "English",
        "aspect_ratio": "9:16"
    }
    resp = client.post("/api/generate", data=form_data)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "SUCCESS"
    job_id = data["job_id"]

    # Storyboard
    sb_resp = client.post("/api/storyboard", json={"job_id": job_id})
    assert sb_resp.status_code == 200

    # Render
    render_resp = client.post("/api/render", json={"job_id": job_id, "aspect_ratio": "9:16"})
    assert render_resp.status_code == 200
    assert render_resp.json()["job_status"] == "COMPLETED"

def test_scenario_2_seed_promotion():
    """
    Scenario 2: Seed promotion video (Dekalb Maize 9108).
    """
    form_data = {
        "prompt": "Create 30-second seed promotion video for maize farmers with advisory tone.",
        "product_name": "Bayer Dekalb 9108",
        "category": "Seeds",
        "duration_seconds": "30",
        "target_audience": "Farmers",
        "tone": "Farmer Advisory",
        "language": "English",
        "aspect_ratio": "16:9"
    }
    resp = client.post("/api/generate", data=form_data)
    assert resp.status_code == 200
    job_id = resp.json()["job_id"]

    sb_resp = client.post("/api/storyboard", json={"job_id": job_id})
    assert sb_resp.status_code == 200

    render_resp = client.post("/api/render", json={"job_id": job_id})
    assert render_resp.status_code == 200

def test_scenario_3_regional_translation():
    """
    Scenario 3: Regional translation into Telugu, Hindi, Marathi, Tamil.
    """
    form_data = {
        "prompt": "Create paddy blast fungicide promo",
        "product_name": "Bayer Nativo",
        "category": "Crop Protection",
        "duration_seconds": "20",
        "language": "Telugu"
    }
    resp = client.post("/api/generate", data=form_data)
    job_id = resp.json()["job_id"]
    client.post("/api/storyboard", json={"job_id": job_id})

    for lang in ["Telugu", "Hindi", "Marathi", "Tamil"]:
        t_resp = client.post("/api/translate", json={"job_id": job_id, "target_language": lang})
        assert t_resp.status_code == 200
        assert t_resp.json()["language"] == lang

def test_scenario_4_editable_brief():
    """
    Scenario 4: User modifies duration, tone, language, audience before rendering.
    """
    form_data = {
        "prompt": "Initial promo for paddy weed control",
        "product_name": "Bayer Council Activ",
        "duration_seconds": "15"
    }
    resp = client.post("/api/generate", data=form_data)
    job_id = resp.json()["job_id"]

    # Generate Storyboard
    sb_resp = client.post("/api/storyboard", json={"job_id": job_id})
    storyboard = sb_resp.json()["storyboard"]

    # User modifies scene narration
    storyboard["scenes"][0]["narration_script"] = "USER EDITED NARRATION: Complete weed control in one spray."

    # Render modified storyboard
    render_resp = client.post("/api/render", json={"job_id": job_id, "storyboard_data": storyboard})
    assert render_resp.status_code == 200

def test_scenario_5_compliance_check():
    """
    Scenario 5: Compliance check ensures approved claims & mandatory disclaimers.
    """
    resp = client.get("/api/company-search?query=Solomon")
    assert resp.status_code == 200
    results = resp.json()["results"]
    assert len(results) > 0
    prod = results[0]
    assert len(prod["approved_claims"]) > 0
    assert len(prod["disclaimers"]) > 0

def test_scenario_6_format_testing():
    """
    Scenario 6: Format testing across 9:16 vertical, 1:1 square, 16:9 landscape.
    """
    for ratio in ["9:16", "1:1", "16:9"]:
        form_data = {
            "prompt": f"Format test for ratio {ratio}",
            "product_name": "Bayer Nativo",
            "aspect_ratio": ratio,
            "duration_seconds": "15"
        }
        resp = client.post("/api/generate", data=form_data)
        job_id = resp.json()["job_id"]
        client.post("/api/storyboard", json={"job_id": job_id})
        render_resp = client.post("/api/render", json={"job_id": job_id, "aspect_ratio": ratio})
        assert render_resp.status_code == 200
