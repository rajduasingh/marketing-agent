import os
from app.db.database import Base, engine, SessionLocal
from app.db.models import Product, ApprovedClaim, SafetyDisclaimer, FAQ

def init_db():
    print("[Init DB] Creating tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if products already exist
        if db.query(Product).count() > 0:
            print("[Init DB] Database already contains products. Skipping seed.")
            return

        print("[Init DB] Seeding initial Bayer product master data...")

        # 1. Bayer Nativo Fungicide
        nativo = Product(
            name="Bayer Nativo",
            category="Crop Protection",
            sub_category="Fungicide",
            active_ingredients="Tebuconazole 50% + Trifloxystrobin 25% w/w WG",
            target_crops="Rice (Paddy), Chilli, Tomato, Mango",
            target_pests_diseases="Blast, Sheath Blight, Powdery Mildew, Anthracnose",
            dosage_guidance="80-120 grams per acre diluted in 200 liters of water",
            description="Broad-spectrum systemic fungicide offering preventive, curative, and eradicative protection against major fungal diseases.",
            brand_tagline="Strong Protection for Greener & Healthier Crops",
            image_url="/static/images/nativo_pack.jpg"
        )
        db.add(nativo)
        db.flush()

        db.add_all([
            ApprovedClaim(
                product_id=nativo.id,
                claim_title="Dual Action Protection",
                claim_text="Combines systemic movement and mesostemic action for dual-layer leaf protection.",
                claim_type="efficacy",
                target_crop="Rice"
            ),
            ApprovedClaim(
                product_id=nativo.id,
                claim_title="Grain Quality Boost",
                claim_text="Enhances grain shining, improves kernel weight, and reduces grain discoloration at harvest.",
                claim_type="yield",
                target_crop="Rice"
            ),
            ApprovedClaim(
                product_id=nativo.id,
                claim_title="Chilli Anthracnose Control",
                claim_text="Provides long-lasting control of chilli fruit rot and dieback.",
                claim_type="efficacy",
                target_crop="Chilli"
            ),
            FAQ(
                product_id=nativo.id,
                question="When should Nativo be applied on Rice?",
                answer="Apply at the panicle initiation stage or at first appearance of blast/sheath blight symptoms."
            )
        ])

        # 2. Bayer Solomon Insecticide
        solomon = Product(
            name="Bayer Solomon",
            category="Crop Protection",
            sub_category="Insecticide",
            active_ingredients="Beta-cyfluthrin 9% + Imidacloprid 21% OD",
            target_crops="Chilli, Cotton, Soybean, Vegetables",
            target_pests_diseases="Aphids, Thrips, Jassids, Whiteflies, Caterpillar pests",
            dosage_guidance="80-100 ml per acre in 200 liters of water",
            description="Oil-dispersion systemic and contact insecticide providing instant knockdown and long residual control against sucking pests.",
            brand_tagline="Instant Knockdown & Lasting Shield Against Sucking Pests",
            image_url="/static/images/solomon_pack.jpg"
        )
        db.add(solomon)
        db.flush()

        db.add_all([
            ApprovedClaim(
                product_id=solomon.id,
                claim_title="Fast Knockdown",
                claim_text="Provides immediate knockdown of tough thrips and aphids within hours of spray.",
                claim_type="efficacy",
                target_crop="Chilli"
            ),
            ApprovedClaim(
                product_id=solomon.id,
                claim_title="OD Formulation Benefit",
                claim_text="Oil Dispersion formulation enhances rainfastness and leaf surface coverage.",
                claim_type="efficacy",
                target_crop="Cotton"
            ),
            FAQ(
                product_id=solomon.id,
                question="Is Solomon effective against Chilli Thrips?",
                answer="Yes, Solomon is highly effective against chilli thrips and aphids due to its dual active ingredient profile."
            )
        ])

        # 3. Bayer Council Activ Herbicide
        council = Product(
            name="Bayer Council Activ",
            category="Crop Protection",
            sub_category="Herbicide",
            active_ingredients="Triafamone 20% + Ethoxysulfuron 10% WG",
            target_crops="Rice (Paddy)",
            target_pests_diseases="Grasses, Sedges, Broadleaf Weeds",
            dosage_guidance="90 grams per acre within 10-15 days of transplanting or sowing",
            description="Early post-emergence selective herbicide controlling major paddy weed spectrum in a single spray.",
            brand_tagline="Complete Paddy Weed Freedom in One Spray",
            image_url="/static/images/council_pack.jpg"
        )
        db.add(council)
        db.flush()

        db.add_all([
            ApprovedClaim(
                product_id=council.id,
                claim_title="Broad-Spectrum Weed Control",
                claim_text="Controls grasses, sedges, and broadleaf weeds simultaneously in direct-seeded and transplanted rice.",
                claim_type="efficacy",
                target_crop="Rice"
            )
        ])

        # 4. Bayer Dekalb 9108 Maize Seed
        dekalb = Product(
            name="Bayer Dekalb 9108",
            category="Seeds",
            sub_category="Hybrid Seed",
            active_ingredients="N/A (Hybrid Corn Seed)",
            target_crops="Maize (Corn)",
            target_pests_diseases="High Yield Potential, Drought Resilience, Stay-Green",
            dosage_guidance="7-8 kg seed per acre at recommended row spacing of 60cm x 20cm",
            description="High-yielding hybrid maize seed with robust cob placement, disease resistance, and high shelling percentage.",
            brand_tagline="More Cobs, More Grain, Higher Profit for Farmers",
            image_url="/static/images/dekalb_pack.jpg"
        )
        db.add(dekalb)
        db.flush()

        db.add_all([
            ApprovedClaim(
                product_id=dekalb.id,
                claim_title="High Shelling Yield",
                claim_text="Delivers high grain-to-cob ratio and heavy test weight kernels.",
                claim_type="yield",
                target_crop="Maize"
            ),
            ApprovedClaim(
                product_id=dekalb.id,
                claim_title="Stay-Green Technology",
                claim_text="Leaves stay green longer until harvest, ensuring maximum grain filling even during dry spells.",
                claim_type="advisory",
                target_crop="Maize"
            ),
            FAQ(
                product_id=dekalb.id,
                question="What season is Dekalb 9108 best suited for?",
                answer="Dekalb 9108 excels in both Kharif and Rabi seasons under irrigated and rainfed conditions."
            )
        ])

        # 5. Bayer Arize 6444 Gold Hybrid Paddy Seed
        arize = Product(
            name="Bayer Arize 6444 Gold",
            category="Seeds",
            sub_category="Hybrid Seed",
            active_ingredients="N/A (Hybrid Paddy Seed)",
            target_crops="Rice (Paddy)",
            target_pests_diseases="Bacterial Leaf Blight (BLB) Tolerance",
            dosage_guidance="6 kg seed per acre for nursery raising",
            description="India's leading hybrid paddy seed featuring built-in genetic tolerance against Bacterial Leaf Blight.",
            brand_tagline="Golden Assurance Against Bacterial Leaf Blight",
            image_url="/static/images/arize_pack.jpg"
        )
        db.add(arize)
        db.flush()

        db.add_all([
            ApprovedClaim(
                product_id=arize.id,
                claim_title="BLB Resistance Assurance",
                claim_text="Contains Xa21 and xa13 resistance genes protecting plants against Bacterial Leaf Blight.",
                claim_type="efficacy",
                target_crop="Rice"
            ),
            ApprovedClaim(
                product_id=arize.id,
                claim_title="Superior Grain Quality",
                claim_text="Produces long slender grains with high milling recovery and attractive market price.",
                claim_type="yield",
                target_crop="Rice"
            )
        ])

        # 6. Regulatory & Safety Disclaimers
        db.add_all([
            SafetyDisclaimer(
                product_id=nativo.id,
                category="Crop Protection",
                disclaimer_text="Use pesticides safely. Always read label and accompanying product information before use. Wear protective gloves and mask during spray application.",
                is_mandatory=True
            ),
            SafetyDisclaimer(
                product_id=solomon.id,
                category="Crop Protection",
                disclaimer_text="Use pesticides safely. Do not spray during peak bee foraging hours. Observe mandatory safety waiting period before crop harvest.",
                is_mandatory=True
            ),
            SafetyDisclaimer(
                product_id=council.id,
                category="Crop Protection",
                disclaimer_text="Use herbicides safely. Ensure proper standing water management as per label recommendation.",
                is_mandatory=True
            ),
            SafetyDisclaimer(
                product_id=dekalb.id,
                category="Seeds",
                disclaimer_text="For optimal performance, follow local agronomic practices and recommended fertilizer schedules.",
                is_mandatory=True
            ),
            SafetyDisclaimer(
                product_id=arize.id,
                category="Seeds",
                disclaimer_text="Seed treated with recommended fungicides. Store in a cool, dry place. Not for food, feed, or oil purpose.",
                is_mandatory=True
            )
        ])

        db.commit()
        print(f"[Init DB] Seed complete. Inserted {db.query(Product).count()} products, {db.query(ApprovedClaim).count()} claims, and {db.query(SafetyDisclaimer).count()} disclaimers.")

    except Exception as e:
        db.rollback()
        print(f"[Init DB] Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
