from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class GenerateRequest(BaseModel):
    prompt: str = Field(..., description="Natural language prompt describing campaign goals")
    product_name: Optional[str] = Field(None, description="Bayer product name (e.g. Bayer Nativo)")
    crop: Optional[str] = Field(None, description="Target crop (e.g. Rice, Chilli, Maize)")
    category: Optional[str] = Field("Crop Protection", description="Crop Protection or Seeds")
    duration_seconds: int = Field(20, description="Video duration in seconds")
    target_audience: str = Field("Farmers", description="Target audience (Farmers, Dealers, Field Sales)")
    tone: str = Field("Farmer Advisory", description="Video tone (Farmer Advisory, High Energy, Urgent Alert)")
    language: str = Field("English", description="Target Indian language or English")
    aspect_ratio: str = Field("9:16", description="Aspect ratio (9:16 vertical, 1:1 square, 16:9 landscape)")
    enable_research: bool = Field(False, description="Enable optional web research mode")

class ResearchRequest(BaseModel):
    query: str = Field(..., description="Research query for crop pest or market context")

class StoryboardRequest(BaseModel):
    job_id: str = Field(..., description="Job ID")
    brief_data: Optional[Dict[str, Any]] = Field(None, description="Optional modified Video Brief")

class TranslateRequest(BaseModel):
    job_id: str = Field(..., description="Job ID")
    target_language: str = Field(..., description="Target Indian language (e.g. Hindi, Marathi, Telugu, Tamil)")

class RenderRequest(BaseModel):
    job_id: str = Field(..., description="Job ID")
    storyboard_data: Optional[Dict[str, Any]] = Field(None, description="Approved scene-by-scene storyboard JSON")
    aspect_ratio: Optional[str] = Field(None, description="Override aspect ratio")

class ProductSearchRequest(BaseModel):
    query: Optional[str] = None
    category: Optional[str] = None
    crop: Optional[str] = None

class GenericResponse(BaseModel):
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None
