"""Context Manager API tool — interface to the 3-tier context system."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class ContextReadInput(BaseModel):
    action: str = Field(description="Action: 'read', 'search', 'list'")
    doc_type: str | None = Field(default=None, description="Document type: US, BR, UC, ADR, GAP, etc.")
    doc_id: str | None = Field(default=None, description="Document ID for read action")
    query: str | None = Field(default=None, description="Search query for semantic search")
    limit: int = Field(default=5, description="Max results for search/list")


class ContextManagerAPITool(BaseTool):
    name: str = "context_manager_api"
    description: str = "Read, search, or list context documents from the 3-tier context system (SQL + pgvector + Markdown)."
    args_schema: type[BaseModel] = ContextReadInput

    def _run(
        self,
        action: str,
        doc_type: str | None = None,
        doc_id: str | None = None,
        query: str | None = None,
        limit: int = 5,
    ) -> str:
        from pathlib import Path

        from src.infrastructure.context.storage import ContextStorage

        storage = ContextStorage(Path("context"))

        if action == "read":
            if not doc_type or not doc_id:
                return "Error: 'read' requires doc_type and doc_id"
            content = storage.read(doc_type, doc_id)
            if content is None:
                return f"Document not found: {doc_type}/{doc_id}"
            return content

        elif action == "list":
            if not doc_type:
                return "Error: 'list' requires doc_type"
            docs = storage.list_docs(doc_type)
            if not docs:
                return f"No documents of type '{doc_type}'"
            return "\n".join(docs[:limit])

        elif action == "search":
            if not query:
                return "Error: 'search' requires a query"
            # Fallback to filesystem search when DB not available
            results = []
            context_root = Path("context")
            for md_file in context_root.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                if query.lower() in content.lower():
                    results.append(f"{md_file.relative_to(context_root)}: {content[:200]}...")
                    if len(results) >= limit:
                        break
            return "\n\n".join(results) if results else "No results found."

        return f"Unknown action: {action}. Use 'read', 'search', or 'list'."
