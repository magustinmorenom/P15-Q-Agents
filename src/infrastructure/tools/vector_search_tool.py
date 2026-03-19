"""Vector search tool for semantic context queries."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class VectorSearchInput(BaseModel):
    query: str = Field(description="Natural language query for semantic search")
    limit: int = Field(default=5, description="Maximum number of results")


class VectorSearchTool(BaseTool):
    name: str = "vector_search"
    description: str = "Semantic search over context documents using pgvector embeddings."
    args_schema: type[BaseModel] = VectorSearchInput

    def _run(self, query: str, limit: int = 5) -> str:
        # Sync fallback — filesystem search
        from pathlib import Path

        results = []
        context_root = Path("context")
        if not context_root.exists():
            return "Context directory not found."

        query_lower = query.lower()
        for md_file in context_root.rglob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
                if query_lower in content.lower():
                    snippet = content[:300].replace("\n", " ")
                    results.append(f"**{md_file.relative_to(context_root)}**\n{snippet}...")
                    if len(results) >= limit:
                        break
            except Exception:
                continue

        return "\n\n---\n\n".join(results) if results else "No matching documents found."
