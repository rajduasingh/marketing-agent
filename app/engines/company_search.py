from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.db.models import Product, ApprovedClaim, SafetyDisclaimer, FAQ

class CompanySearchEngine:
    """
    Search engine over internal Bayer-approved product knowledge base, claims, and disclaimers.
    Ensures marketing claims and advisory advice conform strictly to approved company compliance records.
    """
    def __init__(self, db: Session):
        self.db = db

    def search_products(self, query: str = "", category: str = None, crop: str = None) -> List[Dict[str, Any]]:
        """
        Search for products by query string, category (Crop Protection / Seeds), or crop.
        """
        q = self.db.query(Product)
        if category:
            q = q.filter(Product.category.ilike(f"%{category}%"))
        if crop:
            q = q.filter(Product.target_crops.ilike(f"%{crop}%"))
        
        if query:
            search_term = f"%{query}%"
            q = q.filter(
                (Product.name.ilike(search_term)) |
                (Product.sub_category.ilike(search_term)) |
                (Product.active_ingredients.ilike(search_term)) |
                (Product.target_crops.ilike(search_term)) |
                (Product.target_pests_diseases.ilike(search_term)) |
                (Product.description.ilike(search_term))
            )
        
        products = q.all()
        results = []
        for p in products:
            claims = [
                {"title": c.claim_title, "text": c.claim_text, "type": c.claim_type, "target_crop": c.target_crop}
                for c in p.claims
            ]
            disclaimers = [
                {"text": d.disclaimer_text, "mandatory": d.is_mandatory}
                for d in p.disclaimers
            ]
            faqs = [
                {"question": f.question, "answer": f.answer}
                for f in p.faqs
            ]
            results.append({
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "sub_category": p.sub_category,
                "active_ingredients": p.active_ingredients,
                "target_crops": p.target_crops,
                "target_pests_diseases": p.target_pests_diseases,
                "dosage_guidance": p.dosage_guidance,
                "description": p.description,
                "brand_tagline": p.brand_tagline,
                "image_url": p.image_url,
                "approved_claims": claims,
                "disclaimers": disclaimers,
                "faqs": faqs
            })
        return results

    def get_product_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        products = self.search_products(query=name)
        if products:
            return products[0]
        return None

    def get_mandatory_disclaimer(self, category: str = "Crop Protection", product_name: str = None) -> str:
        """
        Retrieves mandatory safety disclaimer for a given product or general product category.
        """
        if product_name:
            prod = self.get_product_by_name(product_name)
            if prod and prod["disclaimers"]:
                for d in prod["disclaimers"]:
                    if d["mandatory"]:
                        return d["text"]
        
        # General category lookup
        disc = self.db.query(SafetyDisclaimer).filter(SafetyDisclaimer.category.ilike(f"%{category}%")).first()
        if disc:
            return disc.disclaimer_text
        return "Use pesticides safely. Always read label and product information before use."
