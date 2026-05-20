from io import BytesIO
from pypdf import PdfReader
from docx import Document


class FileParserService:

    @staticmethod
    async def parse_file(file_name: str, file_content: bytes) -> str:
        extension = file_name.split(".")[-1].lower()

        if extension == "txt":
            return file_content.decode("utf-8")

        if extension == "pdf":
            pdf = PdfReader(BytesIO(file_content))
            pages = []

            for page in pdf.pages:
                pages.append(page.extract_text() or "")

            return "\n".join(pages)

        if extension == "docx":
            document = Document(BytesIO(file_content))
            paragraphs = [paragraph.text for paragraph in document.paragraphs]
            return "\n".join(paragraphs)

        raise Exception("Unsupported file type")