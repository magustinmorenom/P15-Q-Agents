"""Web search tool for agents."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class WebSearchInput(BaseModel):
    query: str = Field(description="Search query")
    max_results: int = Field(default=5, description="Maximum number of results")


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the web for information. Returns titles, URLs, and snippets."
    args_schema: type[BaseModel] = WebSearchInput

    def _run(self, query: str, max_results: int = 5) -> str:
        try:
            import httpx

            response = httpx.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1},
                timeout=10,
            )
            data = response.json()
            results = []
            for item in data.get("RelatedTopics", [])[:max_results]:
                if "Text" in item:
                    results.append(f"- {item['Text']}")
                    if "FirstURL" in item:
                        results.append(f"  URL: {item['FirstURL']}")
            return "\n".join(results) if results else f"No results found for: {query}"
        except Exception as e:
            return f"Search error: {e}"
