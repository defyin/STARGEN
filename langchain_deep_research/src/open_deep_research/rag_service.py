"""RAG service that bridges to the DocsGPT knowledge base retrievers."""
from __future__ import annotations

import logging
from typing import Any, Iterable, List, Dict, Optional

from open_deep_research.configuration import Configuration
from open_deep_research.utils import log_event

try:  # DocsGPT integration
    from application.retriever.classic_rag import ClassicRAG
except ModuleNotFoundError as exc:  # pragma: no cover
    raise RuntimeError(
        "ClassicRAG retriever is required for the embedded deep research integration"
    ) from exc


LOGGER = logging.getLogger(__name__)


class RAGService:
    """Lightweight adapter that proxies RAG queries to DocsGPT retrievers."""

    def __init__(
        self,
        config: Optional[Configuration] = None,
        collections: Optional[Iterable[str]] = None,
    ) -> None:
        self.config = config
        self._collections = list(collections or [])

    def is_available(self) -> bool:
        """Return whether any knowledge collections are available."""

        return bool(self._active_collections())

    async def search(
        self,
        query: str,
        collection_name: Optional[str] = None,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """Perform a vector search using the DocsGPT retriever stack."""

        return self._search_sync(query, collection_name, top_k)

    def _active_collections(self) -> List[str]:
        if self.config and getattr(self.config, "rag_active_collections", None):
            return list(self.config.rag_active_collections or [])
        return self._collections

    def _search_sync(
        self,
        query: str,
        collection_name: Optional[str],
        top_k: int,
    ) -> List[Dict[str, Any]]:
        collections = (
            [collection_name]
            if collection_name
            else self._active_collections()
        )

        if not collections:
            log_event(self.config, "⚠️ 没有可用的RAG集合")
            return []

        results: List[Dict[str, Any]] = []
        per_collection = max(1, top_k // len(collections))

        for collection in collections:
            try:
                retriever = ClassicRAG(
                    {
                        "question": query,
                        "active_docs": [collection],
                    },
                    chat_history=[],
                    chunks=per_collection,
                    token_limit=getattr(
                        getattr(self.config, "rag_retrieval_config", None),
                        "max_content_length",
                        1000,
                    ),
                )
                docs = retriever.search(query)
            except Exception as exc:  # pragma: no cover - defensive guard
                LOGGER.exception("RAG search failed for collection %s", collection)
                log_event(self.config, f"❌ 检索集合 {collection} 失败: {exc}", logging.ERROR)
                continue

            for doc in docs:
                content = doc.get("text") or doc.get("content") or ""
                metadata = {
                    "title": doc.get("title"),
                    "source": doc.get("source", collection),
                }
                if not content:
                    continue
                results.append(
                    {
                        "content": content,
                        "metadata": metadata,
                        "collection": collection,
                        "similarity": 1.0,  # ClassicRAG does not expose scores
                    }
                )

        # Sort to provide deterministic order
        results.sort(key=lambda item: item.get("similarity", 0), reverse=True)
        return results[:top_k]

    # Compatibility stubs -------------------------------------------------
    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        collection_name: str = "default",
    ) -> bool:
        log_event(
            self.config,
            "ℹ️ add_documents 调用已忽略：DocsGPT集成使用统一向量存储",
            logging.INFO,
        )
        LOGGER.info(
            "add_documents called for collection %s (ignored)", collection_name
        )
        return False

    def get_collection_info(self, collection_name: str) -> Optional[Dict[str, Any]]:
        collections = self._active_collections()
        if collection_name not in collections:
            return None
        return {
            "name": collection_name,
            "count": None,
            "metadata": {},
        }

    def list_collections(self) -> List[str]:
        return self._active_collections()

    def delete_collection(self, collection_name: str) -> bool:
        LOGGER.info(
            "delete_collection called for %s but operation is not supported", collection_name
        )
        return False


class ConfigurableRAGService:
    """Configuration-aware RAG helper that post-processes results."""

    def __init__(self, config: Configuration) -> None:
        self.config = config
        self.retrieval_config = config.rag_retrieval_config
        self._service = RAGService(config, config.rag_active_collections)

    def is_available(self) -> bool:
        return self._service.is_available()

    def get_active_collections(self) -> List[str]:
        return list(self.config.rag_active_collections or [])

    async def search(
        self,
        query: str,
        collection_names: Optional[List[str]] = None,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        if not self.is_available():
            return []

        top_k = top_k or self.retrieval_config.default_top_k
        similarity_threshold = (
            similarity_threshold
            or self.retrieval_config.similarity_threshold
        )

        collections = (
            collection_names
            if collection_names
            else self.get_active_collections()
        )

        all_results: List[Dict[str, Any]] = []
        for collection in collections:
            results = await self._service.search(query, collection, top_k)
            for result in results:
                if result.get("similarity", 0) < similarity_threshold:
                    continue
                content = result.get("content", "")
                if (
                    content
                    and len(content) > self.retrieval_config.max_content_length
                ):
                    result["content"] = (
                        content[: self.retrieval_config.max_content_length] + "..."
                    )
                if not self.retrieval_config.include_metadata:
                    result.pop("metadata", None)
                all_results.append(result)

        all_results.sort(key=lambda item: item.get("similarity", 0), reverse=True)
        return all_results[:top_k]


_rag_service: Optional[RAGService] = None
_configurable_rag_service: Optional[ConfigurableRAGService] = None


def get_rag_service(config: Optional[Configuration] = None) -> RAGService:
    global _rag_service
    if _rag_service is None or config is not None:
        _rag_service = RAGService(config)
    return _rag_service


def get_configurable_rag_service(
    config: Optional[Configuration] = None,
) -> ConfigurableRAGService:
    global _configurable_rag_service
    if _configurable_rag_service is None or config is not None:
        if config is None:
            raise ValueError("Configuration is required to initialize RAG service")
        _configurable_rag_service = ConfigurableRAGService(config)
    return _configurable_rag_service


__all__ = [
    "RAGService",
    "ConfigurableRAGService",
    "get_rag_service",
    "get_configurable_rag_service",
]
