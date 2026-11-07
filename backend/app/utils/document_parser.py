import io
import pypdf

def parse_document(file_bytes: bytes, content_type: str) -> str:
    if content_type in {"text/plain", "text/markdown"}:
        return file_bytes.decode("utf-8")
    
    if content_type == "application/pdf":
        pdf_reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        text_parts = [page.extract_text() for page in pdf_reader.pages if page.extract_text()]
        return "\n".join(text_parts)
    
    raise ValueError(f"Unsupported content type: {content_type}")