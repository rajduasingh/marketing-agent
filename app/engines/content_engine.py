import os
import json
import re
from typing import Dict, Any, List, Optional
try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None

class ContentEngine:
    """
    Content Generation Engine that generates structured Video Briefs, Storyboards,
    voiceover scripts, captions, visual prompts, and CTAs from user prompts and approved product data.
    """
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        if genai and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[ContentEngine] Warning: Could not initialize Gemini client: {e}")

    def generate_brief(
        self,
        user_prompt: str,
        product_data: Optional[Dict[str, Any]] = None,
        external_research: Optional[Dict[str, Any]] = None,
        duration_seconds: int = 20,
        target_audience: str = "Farmers",
        tone: str = "Farmer Advisory",
        language: str = "English",
        aspect_ratio: str = "9:16"
    ) -> Dict[str, Any]:
        """
        Generates an editable Video Brief JSON combining user prompt, approved company claims, and campaign parameters.
        """
        product_name = product_data["name"] if product_data else "Bayer Agri Solution"
        
        # Extract target crop from product data or user prompt
        prompt_lower = user_prompt.lower()
        crops_in_prompt = [c for c in ["chilli", "chili", "rice", "paddy", "maize", "corn", "cotton", "tomato", "sugarcane"] if c in prompt_lower]
        target_crop = crops_in_prompt[0].title() if crops_in_prompt else (product_data["target_crops"].split(",")[0] if product_data and product_data.get("target_crops") else "Crop")
        if target_crop == "Paddy":
            target_crop = "Rice (Paddy)"

        # Extract pest/disease from prompt if mentioned
        pests_in_prompt = [p for p in ["thrips", "aphids", "blast", "sheath blight", "weed", "weeds", "whiteflies", "jassids"] if p in prompt_lower]
        target_pest = pests_in_prompt[0].title() if pests_in_prompt else None

        claims = [c["text"] for c in product_data.get("approved_claims", [])] if product_data else []
        disclaimers = [d["text"] for d in product_data.get("disclaimers", []) if d.get("mandatory")] if product_data else []
        mandatory_disclaimer = disclaimers[0] if disclaimers else "Use pesticides safely. Always read label and product information before use."

        if self.client:
            try:
                system_prompt = f"""
                You are an expert Agricultural Video Marketing Strategist for Bayer.
                Create a structured Video Brief based on the following input:
                User Prompt: {user_prompt}
                Product: {product_name}
                Target Crop: {target_crop}
                Approved Product Claims: {json.dumps(claims)}
                Target Audience: {target_audience}
                Tone: {tone}
                Duration: {duration_seconds} seconds
                Language: {language}
                Aspect Ratio: {aspect_ratio}

                Return strictly valid JSON matching this schema:
                {{
                    "concept_title": "string",
                    "objective": "string",
                    "product_name": "string",
                    "target_crop": "string",
                    "target_audience": "string",
                    "tone": "string",
                    "duration_seconds": number,
                    "aspect_ratio": "string",
                    "selected_language": "string",
                    "approved_claims_used": ["string"],
                    "mandatory_disclaimer": "string",
                    "key_message": "string",
                    "user_prompt": "string"
                }}
                """
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=system_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3
                    )
                )
                brief_json = json.loads(response.text)
                brief_json["user_prompt"] = user_prompt
                return brief_json
            except Exception as e:
                print(f"[ContentEngine] Gemini LLM Brief generation failed, using prompt-aware fallback: {e}")

        # Deterministic Rule Fallback incorporating prompt details
        pest_str = f" for {target_pest} Control" if target_pest else ""
        return {
            "concept_title": f"{product_name} - {target_crop} Protection{pest_str}",
            "objective": f"Address farmer query: '{user_prompt[:80]}...' using Bayer {product_name} approved guidance.",
            "product_name": product_name,
            "target_crop": target_crop,
            "target_audience": target_audience,
            "tone": tone,
            "duration_seconds": duration_seconds,
            "aspect_ratio": aspect_ratio,
            "selected_language": language,
            "approved_claims_used": claims[:2] if claims else [f"Superior protection for {target_crop}"],
            "mandatory_disclaimer": mandatory_disclaimer,
            "key_message": f"Protect your {target_crop} crop against pest threats and maximize harvest yield with Bayer {product_name}.",
            "user_prompt": user_prompt
        }

    def generate_storyboard(self, brief: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates a scene-by-scene Storyboard, script, visual direction, captions, music mood, and CTA from a Video Brief.
        """
        product_name = brief.get("product_name", "Bayer Agri Solution")
        target_crop = brief.get("target_crop", "Crop")
        duration = brief.get("duration_seconds", 20)
        tone = brief.get("tone", "Farmer Advisory")
        language = brief.get("selected_language", "English")
        user_prompt = brief.get("user_prompt", "").lower()
        disclaimer = brief.get("mandatory_disclaimer", "Use pesticides safely. Always read label before use.")
        claims = brief.get("approved_claims_used", [])
        primary_claim = claims[0] if claims else "Maximum protection and higher yield."

        num_scenes = 3 if duration <= 20 else (4 if duration <= 30 else 5)
        scene_duration = round(duration / num_scenes, 1)

        # Detect specific pest or situation from prompt
        pests_found = [p for p in ["thrips", "aphids", "blast", "sheath blight", "weed", "weeds", "whiteflies", "jassids"] if p in user_prompt]
        pest_detail = pests_found[0] if pests_found else "pests and diseases"

        if self.client:
            try:
                system_prompt = f"""
                You are an expert video director creating a scene-by-scene storyboard for a Bayer Agricultural marketing video.
                Brief details: {json.dumps(brief)}

                Generate a {num_scenes}-scene storyboard matching duration {duration} seconds in language '{language}'.
                Return strictly valid JSON matching this schema:
                {{
                    "scenes": [
                        {{
                            "scene_number": 1,
                            "duration_seconds": {scene_duration},
                            "visual_prompt": "Description of image/scene layout",
                            "narration_script": "Voiceover sentence",
                            "text_overlay": "On-screen text headline",
                            "music_mood": "Background audio tone",
                            "transition": "Transition effect (e.g. Crossfade)"
                        }}
                    ],
                    "call_to_action": "Call to action text",
                    "mandatory_disclaimer": "{disclaimer}",
                    "target_language": "{language}"
                }}
                """
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=system_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.3
                    )
                )
                sb_json = json.loads(response.text)
                sb_json["target_language"] = language
                return sb_json
            except Exception as e:
                print(f"[ContentEngine] Gemini LLM Storyboard generation failed, using prompt-aware fallback: {e}")

        # Deterministic Rule Fallback matching user prompt specifics
        if num_scenes == 3:
            scenes = [
                {
                    "scene_number": 1,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Close-up shot of {target_crop} field showing symptoms of {pest_detail}.",
                    "narration_script": f"Are {pest_detail} threatening your {target_crop} crop harvest this season?",
                    "text_overlay": f"Protect {target_crop} From {pest_detail.title()}",
                    "music_mood": "Inspiring Agronomy Advisory",
                    "transition": "Fade In"
                },
                {
                    "scene_number": 2,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Product pack shot of Bayer {product_name} with key active benefits highlighted.",
                    "narration_script": f"Bayer {product_name} offers fast knockdown and dual protection: {primary_claim}",
                    "text_overlay": f"Bayer {product_name} - Advanced Shield",
                    "music_mood": "Confident & Uplifting",
                    "transition": "Crossfade"
                },
                {
                    "scene_number": 3,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Happy farmer standing in a bountiful {target_crop} field holding healthy harvest.",
                    "narration_script": f"Ensure healthy crops and higher market price. Visit your nearest Bayer dealer today!",
                    "text_overlay": f"Maximize Yield & Profit Today!",
                    "music_mood": "High Energy & Celebratory",
                    "transition": "Slide Left"
                }
            ]
        else:
            scenes = [
                {
                    "scene_number": 1,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Overview of {target_crop} field under morning sun.",
                    "narration_script": f"Healthy {target_crop} cultivation requires early identification of {pest_detail}.",
                    "text_overlay": f"Timely {target_crop} Advisory",
                    "music_mood": "Calm Agronomy Advisory",
                    "transition": "Fade In"
                },
                {
                    "scene_number": 2,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Comparison showing leaf damage from {pest_detail} vs healthy treated leaf.",
                    "narration_script": f"Don't let {pest_detail} reduce your crop yield and grain quality.",
                    "text_overlay": f"Stop {pest_detail.title()} Early",
                    "music_mood": "Urgent Alert",
                    "transition": "Crossfade"
                },
                {
                    "scene_number": 3,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Bayer {product_name} pack shot with recommended dosage spray guidance.",
                    "narration_script": f"Bayer {product_name} provides instant action and long-lasting protection.",
                    "text_overlay": f"Bayer {product_name} Shield",
                    "music_mood": "Confident",
                    "transition": "Crossfade"
                },
                {
                    "scene_number": 4,
                    "duration_seconds": scene_duration,
                    "visual_prompt": f"Farmer proudly displaying high-quality {target_crop} produce at harvest.",
                    "narration_script": f"Achieve top market price and golden harvest. Ask for Bayer {product_name}.",
                    "text_overlay": f"Higher Yield, Better Price",
                    "music_mood": "Triumphant",
                    "transition": "Fade Out"
                }
            ]

        return {
            "product_name": product_name,
            "target_crop": target_crop,
            "target_language": language,
            "scenes": scenes,
            "call_to_action": f"Visit your nearest Bayer Agri Dealer or call toll-free 1800-120-4040.",
            "mandatory_disclaimer": disclaimer
        }
