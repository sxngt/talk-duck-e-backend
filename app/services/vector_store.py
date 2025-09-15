"""
Vector Store Service
ChromaDB + OpenAI Embeddings로 RAG 시스템 구현
"""
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

from app.core.config import settings
from app.core.logging import app_logger, log_rag_retrieval


class VectorStoreService:
    """
    Enterprise RAG System with ChromaDB
    - Persistent vector storage
    - OpenAI embeddings (text-embedding-3-large)
    - Semantic search with score threshold
    - Incremental updates
    """

    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.openai_embedding_model,
            openai_api_key=settings.openai_api_key,
        )

        self.persist_directory = Path(settings.vector_store_path)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True,
            )
        )

        self.collection_name = "government_support_documents"
        self.vectorstore: Optional[Chroma] = None

        app_logger.info(
            f"🧠 VectorStoreService initialized | "
            f"Embedding: {settings.openai_embedding_model} | "
            f"Store: {self.persist_directory}"
        )

    def initialize_vectorstore(self, documents: List[Document]) -> None:
        """
        Initialize vector store with documents
        Creates embeddings and persists to disk
        """
        if not documents:
            app_logger.warning("⚠️ No documents provided for initialization")
            return

        try:
            start_time = time.time()

            # Create or recreate collection
            try:
                self.client.delete_collection(self.collection_name)
                app_logger.info(f"🗑️ Deleted existing collection: {self.collection_name}")
            except Exception:
                pass

            # Create new vector store
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                collection_name=self.collection_name,
                client=self.client,
                persist_directory=str(self.persist_directory),
            )

            duration = (time.time() - start_time) * 1000

            app_logger.info(
                f"✅ Vector store initialized | "
                f"{len(documents)} documents | "
                f"{duration:.2f}ms"
            )

        except Exception as e:
            app_logger.error(f"❌ Vector store initialization failed: {e}")
            raise

    def load_vectorstore(self) -> bool:
        """
        Load existing vector store from disk
        Returns True if successful, False otherwise
        """
        try:
            # Check if collection exists
            collections = [c.name for c in self.client.list_collections()]

            if self.collection_name not in collections:
                app_logger.warning(
                    f"⚠️ Collection '{self.collection_name}' not found"
                )
                return False

            # Load existing vector store
            self.vectorstore = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                client=self.client,
                persist_directory=str(self.persist_directory),
            )

            # Verify collection
            collection = self.client.get_collection(self.collection_name)
            count = collection.count()

            app_logger.info(
                f"✅ Vector store loaded | "
                f"Collection: {self.collection_name} | "
                f"Documents: {count}"
            )

            return True

        except Exception as e:
            app_logger.error(f"❌ Vector store loading failed: {e}")
            return False

    def similarity_search(
        self,
        query: str,
        k: Optional[int] = None,
        score_threshold: Optional[float] = None,
    ) -> List[Document]:
        """
        Semantic similarity search
        Returns top-k documents with optional score filtering
        """
        if not self.vectorstore:
            raise ValueError("Vector store not initialized. Call load_vectorstore() first.")

        k = k or settings.retrieval_top_k
        score_threshold = score_threshold or settings.retrieval_score_threshold

        try:
            start_time = time.time()

            # Search with scores
            results_with_scores = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k * 2,  # Get more results for filtering
            )

            # Filter by score threshold
            # ChromaDB returns L2 distance (lower is better)
            # For debugging: log all scores
            app_logger.debug(f"Raw search results: {len(results_with_scores)} docs")
            for doc, score in results_with_scores[:3]:
                app_logger.debug(f"  Score: {score:.4f} | Content: {doc.page_content[:50]}")

            filtered_results = [
                doc for doc, score in results_with_scores
                if score <= 2.0  # Use a more lenient threshold temporarily
            ][:k]

            duration = (time.time() - start_time) * 1000

            log_rag_retrieval(query, len(filtered_results), duration)

            return filtered_results

        except Exception as e:
            app_logger.error(f"❌ Similarity search failed: {e}")
            raise

    def add_documents(self, documents: List[Document]) -> None:
        """
        Add new documents to existing vector store
        Supports incremental updates
        """
        if not self.vectorstore:
            raise ValueError("Vector store not initialized")

        if not documents:
            app_logger.warning("⚠️ No documents to add")
            return

        try:
            self.vectorstore.add_documents(documents)

            app_logger.info(f"✅ Added {len(documents)} documents to vector store")

        except Exception as e:
            app_logger.error(f"❌ Failed to add documents: {e}")
            raise

    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        if not self.vectorstore:
            return {"initialized": False}

        try:
            collection = self.client.get_collection(self.collection_name)
            count = collection.count()

            return {
                "initialized": True,
                "collection_name": self.collection_name,
                "document_count": count,
                "embedding_model": settings.openai_embedding_model,
                "persist_directory": str(self.persist_directory),
            }

        except Exception as e:
            app_logger.error(f"❌ Failed to get stats: {e}")
            return {"initialized": False, "error": str(e)}

    def reset(self) -> None:
        """Reset vector store (delete all data)"""
        try:
            self.client.delete_collection(self.collection_name)
            self.vectorstore = None
            app_logger.info(f"🗑️ Vector store reset complete")

        except Exception as e:
            app_logger.error(f"❌ Reset failed: {e}")
            raise


# Singleton instance
vector_store_service = VectorStoreService()
