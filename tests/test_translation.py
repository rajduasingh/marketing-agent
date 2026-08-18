from app.engines.translation_engine import TranslationEngineWrapper, SUPPORTED_LANGUAGES

def test_translation_wrapper():
    t_engine = TranslationEngineWrapper()
    storyboard = {
        "scenes": [
            {
                "scene_number": 1,
                "narration_script": "Are pest diseases threatening your harvest this season?",
                "text_overlay": "Protect Your Harvest"
            }
        ],
        "call_to_action": "Visit your nearest Bayer Agri Dealer"
    }

    for lang in ["Hindi", "Telugu", "Marathi", "Tamil"]:
        translated = t_engine.translate_storyboard(storyboard, lang)
        assert translated["target_language"] == lang
        assert len(translated["scenes"]) == 1
        scene = translated["scenes"][0]
        assert scene["narration_script"] != ""
        assert scene["text_overlay"] != ""
