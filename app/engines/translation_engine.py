import os
import json
import urllib.parse
import requests
from typing import Dict, Any, List

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None

SUPPORTED_LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "Telugu": "te",
    "Tamil": "ta",
    "Kannada": "kn",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Bengali": "bn"
}

# Authentic Agronomy & Product Terminology Dictionaries for Fallback
SAMPLE_TRANSLATIONS = {
    "Hindi": {
        "Protect Your Harvest": "अपनी फसल को बीमारियों से बचाएं",
        "Advanced Shield": "उन्नत सुरक्षा कवच",
        "Maximize Yield & Profit Today!": "अपनी उपज और लाभ आज ही बढ़ाएं!",
        "Visit your nearest Bayer Agri Dealer": "अपने नजदीकी बायर कृषि डीलर से संपर्क करें",
        "Are pest diseases threatening your harvest this season?": "क्या इस मौसम में कीट और बीमारियां आपकी फसल को नुकसान पहुंचा रही हैं?",
        "Bayer Nativo provides dual-action protection": "बायर नेटिवो दोहरी कार्रवाई सुरक्षा प्रदान करता है",
        "Ensure higher yield and greener crops.": "अधिक उपज और हरी-भरी फसल सुनिश्चित करें।",
        "Use pesticides safely. Always read label before use.": "कीटनाशकों का प्रयोग सावधानीपूर्वक करें। उपयोग से पहले लेबल अवश्य पढ़ें।",
        "Protect Chilli From Thrips": "मिर्च की फसल को थ्रिप्स से बचाएं",
        "Bayer Solomon - Advanced Shield": "बायर सुलेमान - उन्नत सुरक्षा कवच",
        "Timely Chilli Advisory": "मिर्च फसल समयबद्ध सलाह",
        "Stop Thrips Early": "थ्रिप्स कीट को शुरुआती चरण में रोकें",
        "Higher Yield, Better Price": "अधिक उपज, बेहतर बाजार भाव"
    },
    "Telugu": {
        "Protect Your Harvest": "మీ పంటను చీడపీడల నుండి కాపాడుకోండి",
        "Advanced Shield": "అధునాతన రక్షణ కవచం",
        "Maximize Yield & Profit Today!": "మీ దిగుబడి మరియు లాభాలను పెంచుకోండి!",
        "Visit your nearest Bayer Agri Dealer": "మీ సమీపంలోని బేయర్ డీలర్‌ను సంప్రదించండి",
        "Are pest diseases threatening your harvest this season?": "ఈ సీజన్‌లో తెగుళ్లు మీ పంటను నాశనం చేస్తున్నాయా?",
        "Bayer Nativo provides dual-action protection": "బేయర్ నాటివో రెండు రకాల రక్షణను అందిస్తుంది",
        "Ensure higher yield and greener crops.": "అధిక దిగుబడి మరియు పచ్చని పంటలను పొందండి.",
        "Use pesticides safely. Always read label before use.": "పురుగుమందులను సురక్షితంగా ఉపయోగించండి. ఉపయోగించే ముందు లేబుల్ చదవండి.",
        "Protect Chilli From Thrips": "మిరప పంటను తామర పురుగుల నుండి కాపాడుకోండి",
        "Bayer Solomon - Advanced Shield": "బేయర్ సోలమన్ - అధునాతన రక్షణ కవచం",
        "Timely Chilli Advisory": "సకాలంలో మిరప పంట యాజమాన్య సలహా",
        "Stop Thrips Early": "తామర పురుగుల నివారణ త్వరగా చేయండి",
        "Higher Yield, Better Price": "మంచి దిగుబడి, మెరుగైన ధర"
    },
    "Marathi": {
        "Protect Your Harvest": "तुमच्या पिकाचे रोगांपासून संरक्षण करा",
        "Advanced Shield": "प्रगत सुरक्षा कवच",
        "Maximize Yield & Profit Today!": "तुमचे उत्पन्न आणि नफा आजच वाढवा!",
        "Visit your nearest Bayer Agri Dealer": "तुमच्या जवळच्या बायर कृषी विक्रेत्याशी संपर्क साधा",
        "Are pest diseases threatening your harvest this season?": "या हंगामात कीड आणि रोग तुमच्या पिकाला धोका निर्माण करत आहेत का?",
        "Bayer Nativo provides dual-action protection": "बायर नॅटिव्हो दुहेरी संरक्षण प्रदान करते",
        "Ensure higher yield and greener crops.": "अधिक उत्पादन आणि हिरवेगार पीक सुनिश्चित करा.",
        "Use pesticides safely. Always read label before use.": "कीटकनाशकांचा वापर सुरक्षितपणे करा. वापरापूर्वी लेबल नक्की वाचा.",
        "Protect Chilli From Thrips": "मिरची पिकाचे थ्रिप्सपासून संरक्षण करा",
        "Bayer Solomon - Advanced Shield": "बायर सोलोमन - उत्तम सुरक्षा",
        "Stop Thrips Early": "थ्रिप्सचा प्रादुर्भाव वेळेवर थांबवा",
        "Higher Yield, Better Price": "भरघोस उत्पन्न, उत्तम भाव"
    },
    "Tamil": {
        "Protect Your Harvest": "உங்கள் பயிரை நோய்களிலிருந்து பாதுகாக்கவும்",
        "Advanced Shield": "மேம்பட்ட பாதுகாப்பு கவசம்",
        "Maximize Yield & Profit Today!": "உங்கள் மகசூல் மற்றும் லாபத்தை அதிகரிக்கவும்!",
        "Visit your nearest Bayer Agri Dealer": "உங்களுக்கு அருகில் உள்ள பேயர் விநியோகஸ்தரை அணுகவும்",
        "Are pest diseases threatening your harvest this season?": "இந்த பருவத்தில் பூச்சிகள் உங்கள் பயிரை தாக்குகிறதா?",
        "Bayer Nativo provides dual-action protection": "பேயர் நேடிவோ இரட்டை பாதுகாப்பு அளிக்கிறது",
        "Ensure higher yield and greener crops.": "அதிக மகசூல் மற்றும் பசுமையான பயிரை பெறுங்கள்.",
        "Use pesticides safely. Always read label before use.": "பூச்சிக்கொல்லிகளை பாதுகாப்பாக பயன்படுத்தவும். பயன்படுத்துவதற்கு முன் லேபிளை படிக்கவும்.",
        "Protect Chilli From Thrips": "மிளகாய் பயிரை பேன் தாக்குதலிலிருந்து பாதுகாக்கவும்",
        "Bayer Solomon - Advanced Shield": "பேயர் சாலமன் - சிறந்த பாதுகாப்பு",
        "Stop Thrips Early": "பூச்சி தாக்குதலை ஆரம்பத்திலேயே கட்டுப்படுத்தவும்",
        "Higher Yield, Better Price": "அதிக மகசூல், சிறந்த விலை"
    }
}

def translate_via_google_api(text: str, target_lang_code: str, target_language_name: str = "") -> str:
    """
    Translates English text into target Indian language using Google Translate API with dictionary fallback.
    """
    if not text or target_lang_code == "en":
        return text

    # Brand protection and dictionary phrase placeholders
    placeholder_map = {}
    protected_text = text
    placeholder_idx = 0

    # Check local dictionary phrase match first
    lang_dict = SAMPLE_TRANSLATIONS.get(target_language_name, {})
    if text in lang_dict:
        return lang_dict[text]

    for k, v in lang_dict.items():
        if k in protected_text:
            key = f"__DICT_{placeholder_idx}__"
            placeholder_map[key] = v
            protected_text = protected_text.replace(k, key)
            placeholder_idx += 1

    brands = ["Bayer", "Nativo", "Solomon", "Council Activ", "Dekalb 9108", "Dekalb", "Arize 6444", "Arize", "WhatsApp", "Reels"]
    for brand in brands:
        if brand in protected_text:
            key = f"__BRAND_{placeholder_idx}__"
            placeholder_map[key] = brand
            protected_text = protected_text.replace(brand, key)
            placeholder_idx += 1

    try:
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl={target_lang_code}&dt=t&q={urllib.parse.quote(protected_text)}"
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            # Concatenate all sentences from the translation response
            translated_result = "".join([item[0] for item in resp.json()[0] if item[0]])
            for key, orig_text in placeholder_map.items():
                translated_result = translated_result.replace(key, orig_text)
            return translated_result
    except Exception as e:
        print(f"[TranslationEngine] Google API translation fallback notice for '{text[:20]}...': {e}")

    return text

class TranslationEngineWrapper:
    """
    Modular Translation Wrapper supporting Indian Regional Languages.
    Preserves Bayer brand names, dosage units, and agronomic term accuracy.
    """
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        if genai and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[TranslationEngine] Warning: Could not initialize Gemini client: {e}")

    def translate_storyboard(self, storyboard: Dict[str, Any], target_language: str) -> Dict[str, Any]:
        """
        Translates all narration scripts, text overlays, and CTAs in a storyboard to the target language.
        """
        lang_code = SUPPORTED_LANGUAGES.get(target_language, "en")
        if target_language not in SUPPORTED_LANGUAGES or target_language == "English" or lang_code == "en":
            storyboard["target_language"] = "English"
            return storyboard

        translated_sb = json.loads(json.dumps(storyboard))  # Deep copy

        # Option A: Gemini LLM Translation if API key is available
        if self.client:
            try:
                prompt = f"""
                You are an expert agricultural translator for Bayer Crop Science in India.
                Translate the following storyboard narration scripts, text overlays, and Call to Action into {target_language}.
                CRITICAL RULES:
                1. DO NOT translate brand names like 'Bayer', 'Nativo', 'Solomon', 'Council Activ', 'Dekalb', 'Arize'. Keep them in Latin script or natural transliteration.
                2. Keep agronomy tone natural for rural farmers.
                3. Return strictly valid JSON with exact structure as provided.

                Input Storyboard JSON:
                {json.dumps(storyboard)}
                """
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2
                    )
                )
                res_json = json.loads(response.text)
                res_json["target_language"] = target_language
                return res_json
            except Exception as e:
                print(f"[TranslationEngine] Gemini LLM translation failed, falling back to Google Translate API: {e}")

        # Option B: Live Google Translate API Wrapper + Dictionary Fallback
        for scene in translated_sb.get("scenes", []):
            script = scene.get("narration_script", "")
            overlay = scene.get("text_overlay", "")
            
            scene["narration_script"] = translate_via_google_api(script, lang_code, target_language)
            scene["text_overlay"] = translate_via_google_api(overlay, lang_code, target_language)

        cta = translated_sb.get("call_to_action", "")
        translated_sb["call_to_action"] = translate_via_google_api(cta, lang_code, target_language)
        translated_sb["target_language"] = target_language

        return translated_sb
