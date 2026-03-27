from typing import List, Dict, Any, Optional
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGPipeline:
    def __init__(self):
        # Fallback to local HuggingFace embeddings which are free and fast
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100,
            separators=["\n\n", "\n", " ", ""]
        )
        self.collection_name = settings.QDRANT_COLLECTION
        self._init_qdrant()

    def _init_qdrant(self):
        try:
            self.client = QdrantClient(
                host=settings.QDRANT_HOST,
                port=settings.QDRANT_PORT
            )
            # Check if collection exists
            collections = self.client.get_collections().collections
            if not any(c.name == self.collection_name for c in collections):
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
                )
                logger.info(f"Created Qdrant collection: {self.collection_name}")
            
            self.vector_store = Qdrant(
                client=self.client,
                collection_name=self.collection_name,
                embeddings=self.embeddings,
            )
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            logger.warning("Operating without vector database. This will limit RAG capabilities.")
            self.client = None
            self.vector_store = None

    def ingest_resume(self, file_path: str, metadata: Dict[str, Any]) -> bool:
        """
        Parses a PDF resume, chunks it, and stores the embeddings in Qdrant.
        """
        if not self.vector_store:
            logger.error("Vector store not initialized. Skipping ingestion.")
            return False

        try:
            # Document Loading
            loader = PyPDFLoader(file_path)
            documents = loader.load()

            # Assign candidate metadata to all chunks
            for doc in documents:
                doc.metadata.update(metadata)

            # Chunking
            chunks = self.text_splitter.split_documents(documents)

            # Insert into Vector DB
            self.vector_store.add_documents(chunks)
            logger.info(f"Ingested {len(chunks)} chunks for {metadata.get('name', 'Unknown Candidate')}")
            return True
        except Exception as e:
            logger.error(f"Error ingesting resume {file_path}: {e}")
            return False

    def retrieve_candidates(self, job_description: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieves candidates matching a job description based on embedding similarity.
        """
        if not self.vector_store:
            return []
            
        try:
            results = self.vector_store.similarity_search_with_score(job_description, k=k)
            retrieved = []
            for doc, score in results:
                # doc.metadata has our candidate id, name, etc.
                retrieved.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "score": score
                })
            return retrieved
        except Exception as e:
            logger.error(f"Error retrieving candidates: {e}")
            return []

rag_pipeline = RAGPipeline()
