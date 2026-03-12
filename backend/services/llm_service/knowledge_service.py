import os
import logging
from pinecone import Pinecone
from services.llm_service.gemini_client import gemini_client
from core.config import settings

logger = logging.getLogger(__name__)

class KnowledgeService:
    def __init__(self):
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.index = self.pc.Index(self.index_name)
        self.rules_dir = "rules_and_regulations"
        
        if not os.path.exists(self.rules_dir):
            os.makedirs(self.rules_dir)

    async def query_knowledge(self, query: str, top_k: int = 3) -> str:
        """
        Queries Pinecone for relevant documents using Gemini embeddings.
        """
        try:
            vector = await gemini_client.get_embeddings(query)
            
            results = self.index.query(
                vector=vector,
                top_k=top_k,
                include_metadata=True
            )
            
            contexts = [res['metadata']['text'] for res in results['matches']]
            return "\n---\n".join(contexts)
        except Exception as e:
            logger.error(f"Pinecone Query Error: {e}")
            return ""

    async def index_document(self, doc_id: str, text: str):
        """
        Indexes a document chunk into Pinecone.
        """
        try:
            vector = await gemini_client.get_embeddings(text)
            self.index.upsert(
                vectors=[
                    {
                        "id": doc_id,
                        "values": vector,
                        "metadata": {"text": text}
                    }
                ]
            )
            logger.info(f"Indexed document: {doc_id}")
        except Exception as e:
            logger.error(f"Indexing Error: {e}")

knowledge_service = KnowledgeService()
