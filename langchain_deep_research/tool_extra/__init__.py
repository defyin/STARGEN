"""Placeholder integrations for optional research tools."""

from __future__ import annotations

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from open_deep_research.configuration import Configuration


class ForwardSemanticInput(BaseModel):
    query: str = Field(..., description="Search query for forward semantic retrieval")
    top_k: int = Field(10, description="Maximum number of results", ge=1, le=50)


class ForwardSemanticTool(BaseTool):
    name: str = "forward_semantic_search"
    description: str = (
        "Placeholder forward semantic search tool. Returns a message when the real "
        "service is not configured."
    )
    args_schema: type[BaseModel] = ForwardSemanticInput

    def __init__(self, config: Configuration | None) -> None:  # type: ignore[override]
        super().__init__()
        object.__setattr__(self, "_config", config)

    def _run(self, query: str, top_k: int = 10) -> str:
        return self._message()

    async def _arun(self, query: str, top_k: int = 10) -> str:
        return self._message()

    def _message(self) -> str:
        return (
            "Forward semantic search is not configured in this environment. "
            "Please disable the tool in the instance settings or provide an implementation."
        )


def create_forward_semantic_tool(config: Configuration | None) -> BaseTool:
    """Return a placeholder forward semantic tool."""

    return ForwardSemanticTool(config)


__all__ = ["create_forward_semantic_tool", "ForwardSemanticTool"]
