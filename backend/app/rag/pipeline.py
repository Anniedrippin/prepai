# import time
# import logging
# from typing import Optional

# import chromadb
# from chromadb.config import Settings as ChromaSettings
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_community.embeddings import SentenceTransformerEmbeddings
# from langchain_community.vectorstores import Chroma

# from app.core.config import settings

# logger = logging.getLogger(__name__)

# class RAGPipeline:
#     _instance: Optional["RAGPipeline"] = None

#     def __new__(cls):
#         if cls.instance is None:
#             cls._instance = super().__new__(cls)
#             cls._instance._initialized = False
#         return cls._instance
    
#     def __init__(self):
#         if self.initialized:
#             return 
#         self.initialized =  True
#         self.setup()
    
#     def _setup(self):
#         logger.info("Initializing RAG pipeline...")
#         self.embeddings = SentenceTransformerEmbeddings(
#             model_name= settings.EMBEDDING_MODEL
#         )

#         self.chroma_client = chromadb.PersistentClient(
#             path=settings.CHROMA_PERSIST_DIR,
#             settings=ChromaSettings(anonymized_telemetry=False),
#         )

#         self.vetorstore = Chroma(
#             client=self.chroma_client,
#             collection_name="getyourhike_knowledge",
#             embedding_function= self.embeddings,
#         )
        
#         self.text_splitter = RecursiveCharacterTextSplitter(
#             chunk_size=settings.RAG_CHUNK_SIZE,
#             chunk_overlap=settings.RAG_CHUNK_OVERLAP,
#             seperators=["\n\n","\n",". "," ",""],
#         )
#         logger.info("RAG pipeline ready ")

#     def ingest_document(
#             self,
#             content: str,
#             title: str,
#             category: str,
#             source: str = "",
#     )->list[str]:
        
#         chunks = self.text_splitter.create_documents(
#             texts=[content],
#             metadatas=[
#                 {
#                     "title": title,
#                     "category": category,
#                     "souce": source,
#                 }
#             ]
#             *1
#         )
#         logger.info(f"Ingesting '{title}' -> {len(chunks)} chunks")

#         ids = self.vetorstore.add_documents(chunks)
#         return ids

#     def retrieve(self, query: str, category: Optional[str]= None, k: int =None)-> str:

#         k = k or settings.RAG_TOP_K

#         where_filter = {"category": category} if category else None

#         try:
#             docs = self.vetorstore.similarity_search(
#                 query=query,
#                 k=k,
#                 filter= where_filter,
#             )
#             if not docs:
#                 return ""
            
#             context_parts = []
#             for i, doc in enumerate(docs, 1):
#                 meta = doc.metadata
#                 source_label = meta.get("title", "knowledge Base")
#                 context_parts.append(
#                     f"[Source {i}: {source_label}]\n{doc.page_content}"
#                 )

#             return "\n\n---\n\n".join(context_parts)
#         except Exception as e:
#             logger.error(f"RAG retrieval error: {e}")
#             return ""
        
#     def retrieve_with_scores(
#             self,query: str, category: Optional[str]= None, k:int = None
#     )-> list[tuple[str,float]]:
#         k = k or settings.RAG_TOP_K
#         where_filter = {"category": category}if category else None

#         results= self.vetorstore.similarity_search_with_score(
#             query=query,
#             k=k,
#             filter=where_filter,
#         )
#         return [(doc.page_content,score) for doc, score in results]
    
#     def get_collection_stats(self)->dict:
#         collection = self.chroma_client.get_collection("getyourhike_knowledge")
#         return {
#             "total_chunks": collection.count(),
#             "collection_name":"getyourhike_knowledge",
#         }

# rag_pipeline = RAGPipeline()
"""
RAG (Retrieval-Augmented Generation) Pipeline
=============================================
Flow:
1. INGEST: Documents → chunked → embedded → stored in ChromaDB
2. RETRIEVE: Query → embed → similarity search → top-K chunks
3. GENERATE: Retrieved context + prompt → LLM → response

This is what makes the interview questions *context-aware*:
instead of generic questions, we retrieve relevant technical
knowledge from our vector store and feed it to the LLM.
"""
import time
import logging
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

from app.core.config import settings

logger = logging.getLogger(__name__)


class RAGPipeline:
    """
    Singleton RAG pipeline.

    ChromaDB stores document embeddings locally.
    SentenceTransformer creates embeddings (no API key needed).
    LLM calls go through the LLMService separately.
    """

    _instance: Optional["RAGPipeline"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._setup()

    def _setup(self):
        """Initialize embedding model, ChromaDB client, and text splitter."""
        logger.info("Initializing RAG pipeline...")

        # Local embedding model - no API key needed, runs on CPU
        self.embeddings = SentenceTransformerEmbeddings(
            model_name=settings.EMBEDDING_MODEL
        )

        # ChromaDB persistent client
        self.chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # LangChain wrapper around ChromaDB
        self.vectorstore = Chroma(
            client=self.chroma_client,
            collection_name="getyourhike_knowledge",
            embedding_function=self.embeddings,
        )

        # Text splitter for chunking documents
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.RAG_CHUNK_SIZE,
            chunk_overlap=settings.RAG_CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        logger.info("RAG pipeline ready ✓")

    def ingest_document(
        self,
        content: str,
        title: str,
        category: str,
        source: str = "",
    ) -> list[str]:
        """
        Ingest a document into the vector store.

        Steps:
        1. Split document into overlapping chunks
        2. Embed each chunk using SentenceTransformer
        3. Store chunks + metadata in ChromaDB

        Returns: list of ChromaDB chunk IDs
        """
        # Split into chunks
        chunks = self.text_splitter.create_documents(
            texts=[content],
            metadatas=[
                {
                    "title": title,
                    "category": category,
                    "source": source,
                }
            ]
            * 1,  # same metadata for all chunks from this doc
        )

        logger.info(f"Ingesting '{title}' → {len(chunks)} chunks")

        # Add to vectorstore (auto-embeds)
        ids = self.vectorstore.add_documents(chunks)
        return ids

    def retrieve(self, query: str, category: Optional[str] = None, k: int = None) -> str:
        """
        Retrieve relevant context for a query.

        Steps:
        1. Embed the query
        2. Similarity search in ChromaDB
        3. Return concatenated context string

        Args:
            query: The question or topic to find context for
            category: Optional filter (e.g. "python", "system_design")
            k: Number of chunks to retrieve

        Returns:
            Concatenated context string ready to inject into LLM prompt
        """
        k = k or settings.RAG_TOP_K

        # Build filter if category provided
        where_filter = {"category": category} if category else None

        try:
            docs = self.vectorstore.similarity_search(
                query=query,
                k=k,
                filter=where_filter,
            )

            if not docs:
                return ""

            # Concatenate retrieved chunks with source attribution
            context_parts = []
            for i, doc in enumerate(docs, 1):
                meta = doc.metadata
                source_label = meta.get("title", "Knowledge Base")
                context_parts.append(
                    f"[Source {i}: {source_label}]\n{doc.page_content}"
                )

            return "\n\n---\n\n".join(context_parts)

        except Exception as e:
            logger.error(f"RAG retrieval error: {e}")
            return ""

    def retrieve_with_scores(
        self, query: str, category: Optional[str] = None, k: int = None
    ) -> list[tuple[str, float]]:
        """Return (chunk_text, similarity_score) pairs — useful for debugging."""
        k = k or settings.RAG_TOP_K
        where_filter = {"category": category} if category else None

        results = self.vectorstore.similarity_search_with_score(
            query=query,
            k=k,
            filter=where_filter,
        )
        return [(doc.page_content, score) for doc, score in results]

    def get_collection_stats(self) -> dict:
        """Return vector store stats for monitoring."""
        collection = self.chroma_client.get_collection("getyourhike_knowledge")
        return {
            "total_chunks": collection.count(),
            "collection_name": "getyourhike_knowledge",
        }


# Singleton instance
rag_pipeline = RAGPipeline()