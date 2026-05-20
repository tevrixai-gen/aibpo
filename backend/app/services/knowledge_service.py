from app.repositories.knowledge_repository import KnowledgeRepository
from app.services.embedding_service import EmbeddingService
from app.services.file_storage_service import FileStorageService


class KnowledgeService:

    @staticmethod
    async def upload_file(
        db,
        company_id,
        user_id,
        file,
        category,
        namespace,
        file_type
    ):
        uploaded = await FileStorageService.upload_file(file, str(company_id))

        payload = {
            "company_id": company_id,
            "uploaded_by_user_id": user_id,
            "file_name": uploaded["file_name"],
            "original_file_url": uploaded["file_url"],
            "file_type": file_type,
            "category": category,
            "file_size": uploaded["file_size"],
            "checksum": "temp_checksum",
            "namespace": namespace,
            "upload_status": "uploaded",
            "processing_status": "pending"
        }

        return await KnowledgeRepository.create_knowledge_file(db, payload)

