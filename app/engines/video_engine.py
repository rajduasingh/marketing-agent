import os
import json
import tempfile
from typing import Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
import moviepy.editor as mp

from app.engines.provider_adapters import BaseVideoProvider

ASPECT_RATIO_RESOLUTIONS = {
    "9:16": (1080, 1920),   # Vertical WhatsApp / Reels / Shorts
    "1:1": (1080, 1080),    # Square Instagram / Facebook
    "16:9": (1920, 1080)    # Landscape YouTube / Web / Dealer Screen
}

# Color Palette for Bayer Agri Brand Aesthetic
BG_GRADIENT_START = (10, 34, 24)    # Deep Emerald Green
BG_GRADIENT_END = (22, 60, 42)      # Rich Leaf Green
BRAND_BLUE = (0, 145, 204)          # Bayer Blue
ACCENT_GOLD = (245, 166, 35)        # Harvest Gold
TEXT_WHITE = (255, 255, 255)
DISCLAIMER_BG = (15, 23, 42, 220)   # Dark Slate Translucent

def get_font_for_language(lang_str: str, size: int = 32):
    """
    Returns appropriate TrueType font supporting non-Latin Indian regional scripts.
    """
    font_paths_by_lang = {
        "Telugu": [
            "/System/Library/Fonts/KohinoorTelugu.ttc",
            "/System/Library/Fonts/Supplemental/Telugu MN.ttc",
            "/System/Library/Fonts/Supplemental/Telugu Sangam MN.ttc"
        ],
        "Hindi": [
            "/System/Library/Fonts/Supplemental/Devanagari MN.ttc",
            "/System/Library/Fonts/Supplemental/DevanagariMT.ttc",
            "/System/Library/Fonts/Supplemental/ITFDevanagari.ttc"
        ],
        "Marathi": [
            "/System/Library/Fonts/Supplemental/Devanagari MN.ttc",
            "/System/Library/Fonts/Supplemental/DevanagariMT.ttc"
        ],
        "Tamil": [
            "/System/Library/Fonts/Supplemental/Tamil MN.ttc",
            "/System/Library/Fonts/Supplemental/Tamil Sangam MN.ttc"
        ],
        "Kannada": [
            "/System/Library/Fonts/Supplemental/Kannada MN.ttc",
            "/System/Library/Fonts/Supplemental/Kannada Sangam MN.ttc"
        ],
        "Gujarati": [
            "/System/Library/Fonts/KohinoorGujarati.ttc"
        ],
        "Bengali": [
            "/System/Library/Fonts/KohinoorBangla.ttc"
        ]
    }
    
    candidates = font_paths_by_lang.get(lang_str, []) + [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf"
    ]
    
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()

class LocalVideoEngine(BaseVideoProvider):
    """
    Local High-Fidelity Prototype Renderer powered by MoviePy, Pillow, FFmpeg, and gTTS.
    Renders multi-format MP4 videos with animated text overlays, product image compositing,
    narration audio, burned captions, and compliance disclaimers.
    """
    def __init__(self):
        pass

    def create_scene_frame(
        self,
        scene: Dict[str, Any],
        product_name: str,
        width: int,
        height: int,
        target_language: str = "English",
        product_image_path: Optional[str] = None
    ) -> Image.Image:
        """
        Creates a custom stylized slide image with gradient background, product pack composite,
        on-screen text overlay card, and brand headers.
        """
        img = Image.new("RGB", (width, height), BG_GRADIENT_START)
        draw = ImageDraw.Draw(img)

        # 1. Create subtle vertical gradient background
        for y in range(height):
            r = int(BG_GRADIENT_START[0] + (BG_GRADIENT_END[0] - BG_GRADIENT_START[0]) * (y / height))
            g = int(BG_GRADIENT_START[1] + (BG_GRADIENT_END[1] - BG_GRADIENT_START[1]) * (y / height))
            b = int(BG_GRADIENT_START[2] + (BG_GRADIENT_END[2] - BG_GRADIENT_START[2]) * (y / height))
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # 2. Draw Top Brand Banner
        header_height = int(height * 0.1)
        draw.rectangle([(0, 0), (width, header_height)], fill=(0, 40, 30))
        draw.rectangle([(0, header_height - 6), (width, header_height)], fill=BRAND_BLUE)

        header_font = get_font_for_language("English", size=int(height * 0.022))
        body_font = get_font_for_language(target_language, size=int(height * 0.026))

        draw.text((30, int(header_height * 0.3)), "BAYER CROP SCIENCE | AGRI VIDEO PLATFORM", fill=TEXT_WHITE, font=header_font)

        # 3. Product Pack Image / Visual Placeholder Area
        visual_box_top = int(height * 0.15)
        visual_box_bottom = int(height * 0.55)
        
        if product_image_path and os.path.exists(product_image_path):
            try:
                prod_img = Image.open(product_image_path).convert("RGBA")
                # Scale product image to fit box
                max_w = int(width * 0.7)
                max_h = int((visual_box_bottom - visual_box_top) * 0.9)
                prod_img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
                
                pos_x = (width - prod_img.width) // 2
                pos_y = visual_box_top + (visual_box_bottom - visual_box_top - prod_img.height) // 2
                img.paste(prod_img, (pos_x, pos_y), prod_img)
            except Exception as e:
                print(f"[VideoEngine] Error loading product image: {e}")
        else:
            # Styled Visual Card Container
            card_margin = int(width * 0.1)
            draw.rounded_rectangle(
                [(card_margin, visual_box_top), (width - card_margin, visual_box_bottom)],
                radius=20,
                fill=(20, 50, 38),
                outline=ACCENT_GOLD,
                width=3
            )
            draw.text(
                (int(width * 0.2), int((visual_box_top + visual_box_bottom) / 2)),
                f"[ VISUAL: {product_name.upper()} ]",
                fill=ACCENT_GOLD,
                font=header_font
            )

        # 4. On-Screen Headline / Text Overlay Box
        text_box_top = int(height * 0.6)
        text_box_bottom = int(height * 0.82)
        margin = int(width * 0.08)

        draw.rounded_rectangle(
            [(margin, text_box_top), (width - margin, text_box_bottom)],
            radius=16,
            fill=(15, 23, 42),
            outline=BRAND_BLUE,
            width=2
        )

        overlay_text = scene.get("text_overlay", product_name)
        scene_num = scene.get("scene_number", 1)

        draw.text((margin + 20, text_box_top + 20), f"SCENE {scene_num} ({target_language.upper()})", fill=ACCENT_GOLD, font=header_font)
        draw.text((margin + 20, text_box_top + 60), overlay_text, fill=TEXT_WHITE, font=body_font)

        # 5. Mandatory Safety Disclaimer Banner at Bottom
        disclaimer_text = scene.get("mandatory_disclaimer", "Use pesticides safely. Always read label before use.")
        disc_top = int(height * 0.88)
        draw.rectangle([(0, disc_top), (width, height)], fill=(10, 15, 25))
        draw.rectangle([(0, disc_top), (width, disc_top + 4)], fill=ACCENT_GOLD)
        draw.text((30, disc_top + 20), f"DISCLAIMER: {disclaimer_text[:120]}...", fill=(200, 200, 200), font=header_font)

        return img

    def render_video(
        self,
        storyboard: Dict[str, Any],
        output_path: str,
        aspect_ratio: str = "9:16",
        product_image_path: Optional[str] = None
    ) -> str:
        """
        Renders complete multi-scene MP4 video from storyboard JSON and saves output assets.
        """
        width, height = ASPECT_RATIO_RESOLUTIONS.get(aspect_ratio, (1080, 1920))
        scenes = storyboard.get("scenes", [])
        product_name = storyboard.get("product_name", "Bayer Product")
        disclaimer = storyboard.get("mandatory_disclaimer", "Use pesticides safely. Always read label before use.")
        target_lang_str = storyboard.get("target_language") or storyboard.get("selected_language") or "English"

        LANG_CODE_MAP = {
            "English": "en",
            "Hindi": "hi",
            "Telugu": "te",
            "Marathi": "mr",
            "Tamil": "ta",
            "Kannada": "kn",
            "Gujarati": "gu",
            "Punjabi": "pa",
            "Bengali": "bn"
        }
        gtts_lang = LANG_CODE_MAP.get(target_lang_str, "en")

        temp_dir = tempfile.mkdtemp()
        clips = []

        print(f"[VideoEngine] Rendering {len(scenes)} scenes in '{target_lang_str}' for '{product_name}' ({aspect_ratio} {width}x{height})...")

        for idx, scene in enumerate(scenes):
            scene["mandatory_disclaimer"] = disclaimer
            # 1. Create Frame Image with language font
            frame_img = self.create_scene_frame(scene, product_name, width, height, target_lang_str, product_image_path)
            frame_img_path = os.path.join(temp_dir, f"scene_{idx}.png")
            frame_img.save(frame_img_path)

            # 2. Create TTS Narration Audio
            narration_text = scene.get("narration_script", f"Bayer {product_name} Solution.")
            audio_path = os.path.join(temp_dir, f"audio_{idx}.mp3")
            
            try:
                # Use gTTS with target language code
                tts = gTTS(text=narration_text, lang=gtts_lang, slow=False)
                tts.save(audio_path)
                audio_clip = mp.AudioFileClip(audio_path)
                duration = max(scene.get("duration_seconds", 5.0), audio_clip.duration + 0.5)
            except Exception as e:
                print(f"[VideoEngine] TTS Audio generation fallback to 'en' for lang '{gtts_lang}': {e}")
                try:
                    tts = gTTS(text=narration_text, lang='en', slow=False)
                    tts.save(audio_path)
                    audio_clip = mp.AudioFileClip(audio_path)
                    duration = max(scene.get("duration_seconds", 5.0), audio_clip.duration + 0.5)
                except Exception as ex:
                    print(f"[VideoEngine] Error creating audio clip: {ex}")
                    audio_clip = None
                    duration = scene.get("duration_seconds", 5.0)

            # 3. Build Image Clip
            img_clip = mp.ImageClip(frame_img_path).set_duration(duration)
            if audio_clip:
                img_clip = img_clip.set_audio(audio_clip)

            clips.append(img_clip)

        # 4. Concatenate Scene Clips
        final_video = mp.concatenate_videoclips(clips, method="compose")
        
        # 5. Write Final MP4 Video
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        final_video.write_videofile(
            output_path,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=os.path.join(temp_dir, "temp-audio.m4a"),
            remove_temp=True,
            logger=None
        )

        print(f"[VideoEngine] Successfully rendered video to: {output_path}")

        # 6. Generate Companion Export Files (Script TXT, SRT Subtitles, Storyboard Manifest JSON)
        base_path = os.path.splitext(output_path)[0]
        
        # Script TXT
        script_txt_path = f"{base_path}_script.txt"
        with open(script_txt_path, "w", encoding="utf-8") as f:
            f.write(f"PROJECT: {product_name} Video Marketing Script\n")
            f.write(f"LANGUAGE: {target_lang_str}\n")
            f.write(f"ASPECT RATIO: {aspect_ratio}\n")
            f.write(f"CALL TO ACTION: {storyboard.get('call_to_action', '')}\n")
            f.write(f"MANDATORY DISCLAIMER: {disclaimer}\n\n")
            for sc in scenes:
                f.write(f"--- SCENE {sc.get('scene_number')} ({sc.get('duration_seconds')}s) ---\n")
                f.write(f"VISUAL: {sc.get('visual_prompt')}\n")
                f.write(f"NARRATION: {sc.get('narration_script')}\n")
                f.write(f"ON-SCREEN TEXT: {sc.get('text_overlay')}\n\n")

        # Subtitles SRT
        srt_path = f"{base_path}_captions.srt"
        with open(srt_path, "w", encoding="utf-8") as f:
            current_time = 0.0
            for idx, sc in enumerate(scenes):
                dur = sc.get("duration_seconds", 5.0)
                start_str = self.format_srt_time(current_time)
                current_time += dur
                end_str = self.format_srt_time(current_time)
                f.write(f"{idx+1}\n{start_str} --> {end_str}\n{sc.get('text_overlay')}\n\n")

        # Manifest JSON
        manifest_path = f"{base_path}_manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({
                "video_output": output_path,
                "script_output": script_txt_path,
                "srt_output": srt_path,
                "storyboard": storyboard,
                "language": target_lang_str,
                "aspect_ratio": aspect_ratio,
                "resolution": f"{width}x{height}",
                "status": "RENDER_COMPLETE"
            }, f, indent=2)

        return output_path

    @staticmethod
    def format_srt_time(seconds: float) -> str:
        millis = int((seconds - int(seconds)) * 1000)
        secs = int(seconds) % 60
        mins = (int(seconds) // 60) % 60
        hours = int(seconds) // 3600
        return f"{hours:02d}:{mins:02d}:{secs:02d},{millis:03d}"
