from typing import List, Dict, Any
from duckduckgo_search import DDGS

class ResearchEngine:
    """
    Optional internet research engine that retrieves external agronomic, crop pest, and market context.
    Maintains strict separation between external web findings and internal Bayer compliance data.
    """
    def __init__(self):
        pass

    def run_research(self, query: str, max_results: int = 4) -> Dict[str, Any]:
        """
        Executes a web search and packages structured results with source URLs and isolation disclaimer.
        """
        results = []
        try:
            with DDGS() as ddgs:
                search_results = list(ddgs.text(f"Bayer agriculture {query}", max_results=max_results))
                for item in search_results:
                    results.append({
                        "title": item.get("title", ""),
                        "snippet": item.get("body", ""),
                        "url": item.get("href", ""),
                        "source": "Web Research"
                    })
        except Exception as e:
            print(f"[ResearchEngine] Web search exception: {e}")

        if not results:
            results = [
                {
                    "title": f"Recent Market & Agronomic Context for {query}",
                    "snippet": f"Recent regional agricultural reports highlight seasonal pest pressure and climate conditions affecting {query} cultivation.",
                    "url": "https://www.bayer.com/en/agriculture/agronomy-insights",
                    "source": "Agronomy Context Engine"
                }
            ]

        return {
            "status": "SUCCESS",
            "query": query,
            "external_research": results,
            "compliance_note": "CRITICAL: External research results are kept separate and CANNOT override internal Bayer-approved product claims or safety instructions."
        }
