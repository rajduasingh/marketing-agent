import os
import uuid
import shutil
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import VideoJob, AuditLog
from app.api.models import (
    GenerateRequest, ResearchRequest, StoryboardRequest,
    TranslateRequest, RenderRequest, ProductSearchRequest
)
from app.engines.company_search import CompanySearchEngine
from app.engines.research_engine import ResearchEngine
from app.engines.content_engine import ContentEngine
from app.engines.translation_engine import TranslationEngineWrapper
from app.engines.video_engine import LocalVideoEngine

router = APIRouter()

OUTPUTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "outputs")
UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads")
os.makedirs(OUTPUTS_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)

@router.get("/health")
def health_check():
    return {"status": "HEALTHY", "service": "Bayer Agri I2V Marketing Agent Platform API"}

@router.get("/products")
def list_products(query: Optional[str] = None, category: Optional[str] = None, crop: Optional[str] = None, db: Session = Depends(get_db)):
    search_engine = CompanySearchEngine(db)
    products = search_engine.search_products(query=query, category=category, crop=crop)
    return {"status": "SUCCESS", "count": len(products), "products": products}

@router.get("/company-search")
def company_search(query: str = "", category: Optional[str] = None, crop: Optional[str] = None, db: Session = Depends(get_db)):
    search_engine = CompanySearchEngine(db)
    results = search_engine.search_products(query=query, category=category, crop=crop)
    return {"status": "SUCCESS", "query": query, "results": results}

@router.post("/research")
def run_research(req: ResearchRequest):
    research_engine = ResearchEngine()
    results = research_engine.run_research(query=req.query)
    return results

@router.post("/generate")
def create_job(
    prompt: str = Form(...),
    product_name: Optional[str] = Form(None),
    crop: Optional[str] = Form(None),
    category: Optional[str] = Form("Crop Protection"),
    duration_seconds: int = Form(20),
    target_audience: str = Form("Farmers"),
    tone: str = Form("Farmer Advisory"),
    language: str = Form("English"),
    aspect_ratio: str = Form("9:16"),
    enable_research: bool = Form(False),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    job_id = f"job_{uuid.uuid4().hex[:10]}"
    
    # Save uploaded image if present
    uploaded_image_path = None
    if image:
        image_ext = os.path.splitext(image.filename)[1] or ".jpg"
        uploaded_image_path = os.path.join(UPLOADS_DIR, f"{job_id}{image_ext}")
        with open(uploaded_image_path, "wb") as f:
            shutil.copyfileobj(image.file, f)

    search_engine = CompanySearchEngine(db)
    product_data = search_engine.get_product_by_name(product_name) if product_name else None

    # Run optional research if enabled
    research_data = None
    if enable_research:
        r_engine = ResearchEngine()
        research_data = r_engine.run_research(query=f"{product_name or ''} {crop or ''} {prompt}")

    # Generate Video Brief
    c_engine = ContentEngine()
    brief_data = c_engine.generate_brief(
        user_prompt=prompt,
        product_data=product_data,
        external_research=research_data,
        duration_seconds=duration_seconds,
        target_audience=target_audience,
        tone=tone,
        language=language,
        aspect_ratio=aspect_ratio
    )
    if uploaded_image_path:
        brief_data["uploaded_image_path"] = uploaded_image_path

    # Save to Database
    job = VideoJob(
        job_id=job_id,
        prompt=prompt,
        product_name=product_name,
        crop=crop,
        category=category,
        duration_seconds=duration_seconds,
        target_audience=target_audience,
        tone=tone,
        language=language,
        aspect_ratio=aspect_ratio,
        status="BRIEF_GENERATED",
        research_context=research_data,
        brief_data=brief_data
    )
    db.add(job)
    db.add(AuditLog(job_id=job_id, action="JOB_CREATED", details=f"Prompt: {prompt}"))
    db.commit()

    return {
        "status": "SUCCESS",
        "job_id": job_id,
        "job_status": "BRIEF_GENERATED",
        "brief": brief_data,
        "research": research_data
    }

@router.post("/storyboard")
def generate_storyboard(req: StoryboardRequest, db: Session = Depends(get_db)):
    job = db.query(VideoJob).filter(VideoJob.job_id == req.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    brief = req.brief_data or job.brief_data
    c_engine = ContentEngine()
    storyboard_data = c_engine.generate_storyboard(brief)

    target_lang = brief.get("selected_language") or job.language or "English"
    if target_lang and target_lang != "English":
        t_engine = TranslationEngineWrapper()
        storyboard_data = t_engine.translate_storyboard(storyboard_data, target_lang)
        job.translated_script = storyboard_data

    job.brief_data = brief
    job.storyboard_data = storyboard_data
    job.status = "STORYBOARD_GENERATED"
    db.add(AuditLog(job_id=req.job_id, action="STORYBOARD_GENERATED", details=f"Generated storyboard scenes in {target_lang}"))
    db.commit()

    return {
        "status": "SUCCESS",
        "job_id": req.job_id,
        "job_status": job.status,
        "storyboard": storyboard_data
    }

@router.post("/translate")
def translate_script(req: TranslateRequest, db: Session = Depends(get_db)):
    job = db.query(VideoJob).filter(VideoJob.job_id == req.job_id).first()
    if not job or not job.storyboard_data:
        raise HTTPException(status_code=404, detail="Job or storyboard not found")

    t_engine = TranslationEngineWrapper()
    translated_sb = t_engine.translate_storyboard(job.storyboard_data, req.target_language)

    job.translated_script = translated_sb
    job.language = req.target_language
    job.status = "TRANSLATED"
    db.add(AuditLog(job_id=req.job_id, action="TRANSLATED", details=f"Translated to {req.target_language}"))
    db.commit()

    return {
        "status": "SUCCESS",
        "job_id": req.job_id,
        "language": req.target_language,
        "translated_storyboard": translated_sb
    }

@router.post("/render")
def render_video(req: RenderRequest, db: Session = Depends(get_db)):
    job = db.query(VideoJob).filter(VideoJob.job_id == req.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    storyboard = req.storyboard_data or job.translated_script or job.storyboard_data
    if not storyboard:
        raise HTTPException(status_code=400, detail="No storyboard available for rendering")

    aspect_ratio = req.aspect_ratio or job.aspect_ratio or "9:16"
    output_mp4 = os.path.join(OUTPUTS_DIR, f"{req.job_id}.mp4")

    # Search for product image if available
    product_img_path = job.brief_data.get("uploaded_image_path") if job.brief_data else None
    
    renderer = LocalVideoEngine()
    try:
        final_mp4_path = renderer.render_video(
            storyboard=storyboard,
            output_path=output_mp4,
            aspect_ratio=aspect_ratio,
            product_image_path=product_img_path
        )
        
        base_path = os.path.splitext(output_mp4)[0]
        job.output_video_path = f"/outputs/{req.job_id}.mp4"
        job.output_script_path = f"/outputs/{req.job_id}_script.txt"
        job.output_srt_path = f"/outputs/{req.job_id}_captions.srt"
        job.output_manifest_path = f"/outputs/{req.job_id}_manifest.json"
        job.status = "COMPLETED"

        db.add(AuditLog(job_id=req.job_id, action="RENDER_COMPLETED", details=f"Rendered {aspect_ratio} MP4"))
        db.commit()

        return {
            "status": "SUCCESS",
            "job_id": req.job_id,
            "job_status": "COMPLETED",
            "download_urls": {
                "video": job.output_video_path,
                "script": job.output_script_path,
                "captions": job.output_srt_path,
                "manifest": job.output_manifest_path
            }
        }
    except Exception as e:
        job.status = "FAILED"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Rendering failed: {str(e)}")

@router.get("/jobs/{job_id}")
def get_job_status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(VideoJob).filter(VideoJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "status": "SUCCESS",
        "job": {
            "job_id": job.job_id,
            "prompt": job.prompt,
            "product_name": job.product_name,
            "crop": job.crop,
            "category": job.category,
            "duration_seconds": job.duration_seconds,
            "target_audience": job.target_audience,
            "tone": job.tone,
            "language": job.language,
            "aspect_ratio": job.aspect_ratio,
            "job_status": job.status,
            "brief": job.brief_data,
            "storyboard": job.storyboard_data,
            "translated_script": job.translated_script,
            "download_urls": {
                "video": job.output_video_path,
                "script": job.output_script_path,
                "captions": job.output_srt_path,
                "manifest": job.output_manifest_path
            } if job.status == "COMPLETED" else None,
            "created_at": job.created_at,
            "updated_at": job.updated_at
        }
    }
