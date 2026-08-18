import os
import json
import tempfile
import streamlit as st

from app.db.database import SessionLocal
from app.db.init_db import init_db
from app.db.models import VideoJob, Product
from app.engines.company_search import CompanySearchEngine
from app.engines.research_engine import ResearchEngine
from app.engines.content_engine import ContentEngine
from app.engines.translation_engine import TranslationEngineWrapper, SUPPORTED_LANGUAGES
from app.engines.video_engine import LocalVideoEngine

st.set_page_config(
    page_title="Bayer Agri I2V Video Platform",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #00c88c;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #0091dc;
        margin-bottom: 1.5rem;
    }
    .stButton>button {
        background: linear-gradient(135deg, #0091dc, #00c88c);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

# Initialize DB on startup
try:
    init_db()
except Exception:
    pass

st.markdown('<div class="main-header">🌾 Bayer Agri Image-to-Video Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Controlled AI Co-Creation Marketing & Advisory Video Agent</div>', unsafe_allow_html=True)

db = SessionLocal()
search_engine = CompanySearchEngine(db)

tabs = st.tabs(["🎬 Create Video Campaign", "🔍 Approved Product Master", "🌐 Internet Research", "📊 Download Center & Audit Logs"])

# TAB 1: CREATE VIDEO CAMPAIGN
with tabs[0]:
    col_input, col_preview = st.columns([1, 1])

    with col_input:
        st.subheader("1. Campaign Prompt & Parameters")
        user_prompt = st.text_area(
            "Campaign Prompt / Key Advisory Goal",
            "Create a 20-second vertical WhatsApp video for chilli farmers explaining pest identification and introducing Bayer Solomon in Telugu."
        )

        products = search_engine.search_products()
        product_names = [p["name"] for p in products]
        selected_product_name = st.selectbox("Select Bayer Product", product_names, index=1)
        selected_product = search_engine.get_product_by_name(selected_product_name)

        col_opts1, col_opts2 = st.columns(2)
        with col_opts1:
            duration = st.selectbox("Duration (Sec)", [15, 20, 30, 45], index=1)
            aspect_ratio = st.selectbox("Aspect Ratio", ["9:16", "1:1", "16:9"], index=0)
            target_lang = st.selectbox("Language", list(SUPPORTED_LANGUAGES.keys()), index=2)
        with col_opts2:
            target_audience = st.selectbox("Target Audience", ["Farmers", "Dealers", "Field Sales Teams"], index=0)
            tone = st.selectbox("Tone", ["Farmer Advisory", "High Energy Commercial", "Urgent Alert"], index=0)
            enable_research = st.checkbox("Enable Internet Research Mode", value=False)

        uploaded_file = st.file_uploader("Upload Product / Field Photo (Optional)", type=["jpg", "jpeg", "png"])
        uploaded_img_path = None
        if uploaded_file:
            uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
            os.makedirs(uploads_dir, exist_ok=True)
            uploaded_img_path = os.path.join(uploads_dir, uploaded_file.name)
            with open(uploaded_img_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.image(uploaded_file, caption="Uploaded Product Image", width=150)

        if st.button("⚡ Generate Editable Video Brief"):
            with st.spinner("Analyzing prompt & generating brief..."):
                research_context = None
                if enable_research:
                    r_engine = ResearchEngine()
                    research_context = r_engine.run_research(f"{selected_product_name} {user_prompt}")

                c_engine = ContentEngine()
                brief = c_engine.generate_brief(
                    user_prompt=user_prompt,
                    product_data=selected_product,
                    external_research=research_context,
                    duration_seconds=duration,
                    target_audience=target_audience,
                    tone=tone,
                    language=target_lang,
                    aspect_ratio=aspect_ratio
                )
                if uploaded_img_path:
                    brief["uploaded_image_path"] = uploaded_img_path

                storyboard = c_engine.generate_storyboard(brief)

                if target_lang != "English":
                    t_engine = TranslationEngineWrapper()
                    storyboard = t_engine.translate_storyboard(storyboard, target_lang)

                st.session_state["current_brief"] = brief
                st.session_state["current_storyboard"] = storyboard
                st.session_state["current_product"] = selected_product
                st.success("Video Brief and Storyboard generated successfully!")

    with col_preview:
        st.subheader("2. Review & Edit Storyboard")

        if "current_storyboard" in st.session_state:
            storyboard = st.session_state["current_storyboard"]
            st.info(f"**Mandatory Safety Disclaimer:** {storyboard.get('mandatory_disclaimer')}")

            scenes = storyboard.get("scenes", [])
            for idx, scene in enumerate(scenes):
                with st.expander(f"Scene {scene.get('scene_number')} ({scene.get('duration_seconds')}s)", expanded=True):
                    scene["visual_prompt"] = st.text_input(f"Visual Direction #{idx+1}", scene.get("visual_prompt"), key=f"vis_{idx}")
                    scene["narration_script"] = st.text_area(f"Voiceover Script #{idx+1}", scene.get("narration_script"), key=f"scr_{idx}")
                    scene["text_overlay"] = st.text_input(f"On-Screen Overlay #{idx+1}", scene.get("text_overlay"), key=f"over_{idx}")

            st.write(f"**Call to Action:** {storyboard.get('call_to_action')}")

            if st.button("🎥 Render Test MP4 Video"):
                with st.spinner("Rendering MP4 video, narration audio, captions, and overlays..."):
                    outputs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
                    os.makedirs(outputs_dir, exist_ok=True)
                    output_mp4 = os.path.join(outputs_dir, "streamlit_render.mp4")

                    prod_img = st.session_state.get("current_brief", {}).get("uploaded_image_path")

                    storyboard["target_language"] = target_lang
                    renderer = LocalVideoEngine()
                    rendered_path = renderer.render_video(
                        storyboard=storyboard,
                        output_path=output_mp4,
                        aspect_ratio=aspect_ratio,
                        product_image_path=prod_img
                    )

                    st.success("Render complete!")
                    st.video(rendered_path)

                    base_path = os.path.splitext(rendered_path)[0]
                    col_d1, col_d2 = st.columns(2)
                    with col_d1:
                        with open(rendered_path, "rb") as f:
                            st.download_button("Download MP4 Video", f, file_name="bayer_agri_video.mp4", mime="video/mp4")
                        with open(f"{base_path}_script.txt", "rb") as f:
                            st.download_button("Download Script TXT", f, file_name="script.txt")
                    with col_d2:
                        with open(f"{base_path}_captions.srt", "rb") as f:
                            st.download_button("Download SRT Subtitles", f, file_name="captions.srt")
                        with open(f"{base_path}_manifest.json", "rb") as f:
                            st.download_button("Download Manifest JSON", f, file_name="manifest.json")
        else:
            st.info("Fill out the campaign parameters on the left and click 'Generate Editable Video Brief' to start.")

# TAB 2: PRODUCT MASTER DATABASE
with tabs[1]:
    st.subheader("Bayer Approved Product Master Database & Compliance Rules")
    products = search_engine.search_products()
    for p in products:
        with st.expander(f"📦 {p['name']} ({p['category']} - {p['sub_category']})"):
            st.write(f"**Active Ingredients:** {p['active_ingredients']}")
            st.write(f"**Target Crops:** {p['target_crops']}")
            st.write(f"**Target Pests / Benefits:** {p['target_pests_diseases']}")
            st.write(f"**Dosage Guidance:** {p['dosage_guidance']}")
            st.write(f"**Description:** {p['description']}")
            st.write("**Approved Claims:**")
            for c in p['approved_claims']:
                st.markdown(f"- **{c['title']}** ({c['type']}): {c['text']}")
            st.write("**Mandatory Safety Disclaimers:**")
            for d in p['disclaimers']:
                st.markdown(f"- ⚠️ {d['text']}")

# TAB 3: INTERNET RESEARCH
with tabs[2]:
    st.subheader("Isolated Internet Research Engine")
    r_query = st.text_input("Enter agronomic query or market topic", "Chilli thrips outbreak weather pattern India 2026")
    if st.button("Run Web Research"):
        r_engine = ResearchEngine()
        results = r_engine.run_research(r_query)
        st.json(results)

# TAB 4: AUDIT LOGS
with tabs[3]:
    st.subheader("Audit Trail & Generated Job History")
    jobs = db.query(VideoJob).order_by(VideoJob.created_at.desc()).all()
    if jobs:
        for j in jobs:
            st.markdown(f"**Job ID:** `{j.job_id}` | **Status:** `{j.status}` | **Product:** `{j.product_name}` | **Language:** `{j.language}` | **Date:** `{j.created_at}`")
    else:
        st.info("No job logs recorded yet.")
