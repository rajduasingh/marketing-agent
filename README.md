# 🌾 Bayer Agri Image-to-Video (I2V) Marketing Agent Platform

Controlled AI Co-Creation Marketing & Agronomy Advisory Video Platform for **Bayer Agri Input Products** (Crop Protection and Seeds).

---

## 🌟 Features

- **Multi-Modal Chat & Prompt Studio**: Accepts natural language campaign prompts, target crop specifications, campaign duration (15s, 20s, 30s, 45s), target audience (Farmers, Dealers, Field Sales), tone (Farmer Advisory, High Energy, Urgent Alert), aspect ratio, and Indian regional languages.
- **Approved Product Knowledge Base (SQLite)**: Pre-populated database with authentic Bayer products (*Nativo*, *Solomon*, *Council Activ*, *Dekalb 9108*, *Arize 6444 Gold*), active ingredients, approved claims, and mandatory safety disclaimers.
- **Isolated Internet Research Engine**: Supplemental web research with citation tracking, strictly separated from internal compliance data.
- **Editable Video Brief & Storyboard Editor**: Interactive scene-by-scene script editor allowing human review and editing of visual directions, voiceover narration scripts, text overlays, and Call-to-Action before rendering.
- **Regional Indian Language Translation Wrapper**: Pluggable wrapper supporting **8 Indian Languages** (*Hindi, Telugu, Marathi, Tamil, Kannada, Gujarati, Punjabi, Bengali*) while preserving Bayer brand names and agronomic terminology.
- **Multi-Format Video Engine**: MoviePy + FFmpeg renderer generating `9:16` Vertical (WhatsApp/Reels), `1:1` Square (Instagram/Facebook), and `16:9` Landscape (YouTube/Web) MP4 videos with native TTS audio narration and burned captions.
- **Asset Download & Export Center**: Export MP4 video, script TXT, SRT subtitles, and JSON asset manifest.
- **Enterprise Abstraction Layer**: Pluggable provider adapters for Runway, HeyGen, and Google Veo.

---

## 🏗 System Architecture

```
marketing-agent/
├── app/
│   ├── main.py                   # FastAPI application server & static file host
│   ├── api/
│   │   ├── endpoints.py          # REST API routes (/api/*)
│   │   └── models.py             # Pydantic request/response schemas
│   ├── db/
│   │   ├── database.py           # SQLite connection & ORM helpers
│   │   ├── models.py             # SQLAlchemy models for products, claims, jobs, audit logs
│   │   └── init_db.py            # Pre-populates Bayer product master data
│   ├── engines/
│   │   ├── company_search.py     # Approved product knowledge base search engine
│   │   ├── research_engine.py    # Isolated internet research engine
│   │   ├── content_engine.py     # LLM Video Brief & Storyboard generator
│   │   ├── translation_engine.py # Regional Indian language translation wrapper
│   │   ├── video_engine.py       # MoviePy / FFmpeg video rendering engine
│   │   └── provider_adapters.py  # Enterprise video engine API adapters (Veo, Runway, HeyGen)
│   └── static/
│       ├── css/style.css         # Modern glassmorphism styling
│       ├── js/app.js             # Interactive step editor & video player JS
│       └── index.html            # Main HTML5 web interface
├── app_streamlit.py              # Streamlit interactive dashboard UI
├── tests/                        # 15-test automated test suite (pytest)
├── requirements.txt              # Dependency specifications
└── README.md                     # Documentation
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/rajduasingh/marketing-agent.git
cd marketing-agent

# Create python virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch FastAPI Web Application (Recommended)

```bash
PYTHONPATH=. python3 -m uvicorn app.main:app --port 8000 --reload
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

### 3. Launch Streamlit Interactive Dashboard

```bash
PYTHONPATH=. streamlit run app_streamlit.py
```
Open **[http://localhost:8501](http://localhost:8501)** in your browser.

---

## 🧪 Testing

Run the full automated test suite (15 unit and integration test cases):

```bash
PYTHONPATH=. pytest tests/ -v
```

---

## 📡 REST API Specification

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `POST /api/generate` | POST | Create video campaign job from prompt, settings, and optional image |
| `GET /api/company-search` | GET | Search product master database and approved claims |
| `POST /api/research` | POST | Run optional internet research query |
| `POST /api/storyboard` | POST | Generate/regenerate Video Brief & Storyboard scenes |
| `POST /api/translate` | POST | Translate storyboard script & overlays into target Indian language |
| `POST /api/render` | POST | Render test MP4 video, TTS narration, and captions |
| `GET /api/jobs/{job_id}` | GET | Retrieve job status and output URLs |
| `GET /api/products` | GET | List available Bayer products and categories |
