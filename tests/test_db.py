import pytest
from app.db.database import SessionLocal
from app.db.init_db import init_db
from app.engines.company_search import CompanySearchEngine

@pytest.fixture(scope="module")
def setup_db():
    init_db()
    db = SessionLocal()
    yield db
    db.close()

def test_product_search_nativo(setup_db):
    search_engine = CompanySearchEngine(setup_db)
    products = search_engine.search_products(query="Nativo")
    assert len(products) > 0
    nativo = products[0]
    assert nativo["name"] == "Bayer Nativo"
    assert "Fungicide" in nativo["sub_category"]
    assert len(nativo["approved_claims"]) > 0

def test_product_search_dekalb(setup_db):
    search_engine = CompanySearchEngine(setup_db)
    products = search_engine.search_products(query="Dekalb")
    assert len(products) > 0
    dekalb = products[0]
    assert dekalb["category"] == "Seeds"

def test_mandatory_disclaimer_retrieval(setup_db):
    search_engine = CompanySearchEngine(setup_db)
    disc = search_engine.get_mandatory_disclaimer(product_name="Bayer Solomon")
    assert "pesticides safely" in disc.lower() or "read label" in disc.lower()
