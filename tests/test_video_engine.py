import os
import tempfile
import pytest
from app.engines.video_engine import LocalVideoEngine

def test_video_rendering_formats():
    renderer = LocalVideoEngine()
    storyboard = {
        "product_name": "Bayer Nativo",
        "mandatory_disclaimer": "Use pesticides safely. Always read label before use.",
        "call_to_action": "Call 1800-120-4040",
        "scenes": [
            {
                "scene_number": 1,
                "duration_seconds": 2.0,
                "visual_prompt": "Rice field with blast control",
                "narration_script": "Protect your rice crop with Bayer Nativo.",
                "text_overlay": "Bayer Nativo Protection"
            }
        ]
    }

    temp_dir = tempfile.mkdtemp()
    
    # Test 9:16 Vertical
    output_916 = os.path.join(temp_dir, "test_916.mp4")
    renderer.render_video(storyboard, output_916, aspect_ratio="9:16")
    assert os.path.exists(output_916)
    assert os.path.getsize(output_916) > 0
    assert os.path.exists(os.path.join(temp_dir, "test_916_script.txt"))
    assert os.path.exists(os.path.join(temp_dir, "test_916_captions.srt"))
    assert os.path.exists(os.path.join(temp_dir, "test_916_manifest.json"))

    # Test 1:1 Square
    output_11 = os.path.join(temp_dir, "test_11.mp4")
    renderer.render_video(storyboard, output_11, aspect_ratio="1:1")
    assert os.path.exists(output_11)

    # Test 16:9 Landscape
    output_169 = os.path.join(temp_dir, "test_169.mp4")
    renderer.render_video(storyboard, output_169, aspect_ratio="16:9")
    assert os.path.exists(output_169)
