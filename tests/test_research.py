from app.engines.research_engine import ResearchEngine

def test_research_engine_execution():
    r_engine = ResearchEngine()
    results = r_engine.run_research("Chilli thrips management")
    assert results["status"] == "SUCCESS"
    assert "external_research" in results
    assert len(results["external_research"]) > 0
    first_res = results["external_research"][0]
    assert "url" in first_res
    assert "title" in first_res
    assert "compliance_note" in results
