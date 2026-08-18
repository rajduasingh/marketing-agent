from app.engines.content_engine import ContentEngine

def test_generate_brief():
    c_engine = ContentEngine()
    product_data = {
        "name": "Bayer Solomon",
        "target_crops": "Chilli, Cotton",
        "approved_claims": [{"text": "Fast knockdown of sucking pests"}],
        "disclaimers": [{"text": "Use pesticides safely.", "mandatory": True}]
    }
    brief = c_engine.generate_brief(
        user_prompt="Create chilli thrips protection video",
        product_data=product_data,
        duration_seconds=20,
        target_audience="Farmers",
        tone="Farmer Advisory"
    )
    assert brief["product_name"] == "Bayer Solomon"
    assert brief["duration_seconds"] == 20
    assert "mandatory_disclaimer" in brief

def test_generate_storyboard():
    c_engine = ContentEngine()
    brief = {
        "product_name": "Bayer Dekalb 9108",
        "target_crop": "Maize",
        "duration_seconds": 30,
        "tone": "Farmer Advisory",
        "mandatory_disclaimer": "For optimal performance follow agronomy recommendations.",
        "approved_claims_used": ["High shelling yield"]
    }
    sb = c_engine.generate_storyboard(brief)
    assert "scenes" in sb
    assert len(sb["scenes"]) >= 3
    assert "call_to_action" in sb
    first_scene = sb["scenes"][0]
    assert "visual_prompt" in first_scene
    assert "narration_script" in first_scene
    assert "text_overlay" in first_scene
