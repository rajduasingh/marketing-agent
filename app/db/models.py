import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False)  # "Crop Protection" or "Seeds"
    sub_category = Column(String(50))              # "Fungicide", "Insecticide", "Herbicide", "Hybrid Seed"
    active_ingredients = Column(String(255))
    target_crops = Column(Text)                    # Comma-separated or JSON list
    target_pests_diseases = Column(Text)           # Target pests or benefits
    dosage_guidance = Column(Text)
    description = Column(Text)
    brand_tagline = Column(String(255))
    image_url = Column(String(255))

    claims = relationship("ApprovedClaim", back_populates="product", cascade="all, delete-orphan")
    disclaimers = relationship("SafetyDisclaimer", back_populates="product", cascade="all, delete-orphan")
    faqs = relationship("FAQ", back_populates="product", cascade="all, delete-orphan")

class ApprovedClaim(Base):
    __tablename__ = "approved_claims"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    claim_title = Column(String(150), nullable=False)
    claim_text = Column(Text, nullable=False)
    claim_type = Column(String(50), default="efficacy") # "efficacy", "yield", "safety", "advisory"
    target_crop = Column(String(100))

    product = relationship("Product", back_populates="claims")

class SafetyDisclaimer(Base):
    __tablename__ = "safety_disclaimers"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True) # Nullable if general category disclaimer
    category = Column(String(50), nullable=False)                         # "Crop Protection", "Seeds", "General"
    disclaimer_text = Column(Text, nullable=False)
    is_mandatory = Column(Boolean, default=True)

    product = relationship("Product", back_populates="disclaimers")

class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    product = relationship("Product", back_populates="faqs")

class VideoJob(Base):
    __tablename__ = "video_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(50), unique=True, index=True, nullable=False)
    prompt = Column(Text, nullable=False)
    product_name = Column(String(100))
    crop = Column(String(100))
    category = Column(String(50))
    duration_seconds = Column(Integer, default=20)
    target_audience = Column(String(100), default="Farmers")
    tone = Column(String(50), default="Farmer Advisory")
    language = Column(String(50), default="English")
    aspect_ratio = Column(String(20), default="9:16")
    status = Column(String(50), default="CREATED")  # CREATED, BRIEF_GENERATED, STORYBOARD_GENERATED, TRANSLATED, RENDERING, COMPLETED, FAILED
    
    research_context = Column(JSON, nullable=True)
    brief_data = Column(JSON, nullable=True)
    storyboard_data = Column(JSON, nullable=True)
    translated_script = Column(JSON, nullable=True)
    
    output_video_path = Column(String(255), nullable=True)
    output_script_path = Column(String(255), nullable=True)
    output_srt_path = Column(String(255), nullable=True)
    output_manifest_path = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(50), index=True, nullable=False)
    action = Column(String(100), nullable=False)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
