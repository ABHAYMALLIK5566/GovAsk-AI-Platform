from __future__ import annotations

from pathlib import Path
from typing import Optional

from llama_index.core import Settings, SimpleDirectoryReader, Document as LlamaDocument
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import TextNode
from llama_index.readers.file import PDFReader, DocxReader
from llama_index.retrievers.bm25 import BM25Retriever
from bs4 import BeautifulSoup

from config import settings as app_settings
from providers import get_llm_provider, get_embedding_provider
from database.operations import (
    create_document,
    save_chunk,
    update_document_chunk_count,
    get_chunks,
)
from rag.ocr import looks_like_scanned, ocr_pdf, ocr_image
from rag.structure_extraction import chunk_structure_metadata
from core.logging_config import get_logger

logger = get_logger(__name__)

_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp"}
_READERS = {".pdf": PDFReader(), ".docx": DocxReader()}

def _extract_html_text(file_path: Path) -> str:

    html = file_path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    lines = [line.strip() for line in soup.get_text(separator="\n").splitlines()]
    return "\n".join(line for line in lines if line)

def configure_models() -> None:
    llm_provider = get_llm_provider()
    embed_provider = get_embedding_provider()

    Settings.embed_model = embed_provider.as_llama_index_embed_model()
    Settings.llm = llm_provider.as_llama_index_llm()

    logger.info(
        "rag_models_configured",
        extra={
            "llm_provider": llm_provider.name,
            "llm_model": getattr(llm_provider, "model", "?"),
            "embedding_provider": embed_provider.name,
            "embedding_model": getattr(embed_provider, "model", "?"),
        },
    )

def bm25_for_department(department_id: Optional[int] = None, service_id: Optional[int] = None) -> Optional[BM25Retriever]:
    rows = get_chunks(department_id=department_id, service_id=service_id)
    if not rows:
        return None
    nodes = [
        TextNode(
            text=row["content"],
            metadata=row["metadata"] or {},
            id_=str(row["chunk_id"]),
        )
        for row in rows
    ]
    return BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=app_settings.TOP_K)

def _extract_text(file_path: Path) -> str:

    ext = file_path.suffix.lower()

    if ext in _IMAGE_EXTENSIONS:
        return ocr_image(file_path)

    if ext in (".html", ".htm"):
        return _extract_html_text(file_path)

    extractor = {ext: _READERS[ext]} if ext in _READERS else {}
    reader = SimpleDirectoryReader(input_files=[str(file_path)], file_extractor=extractor)
    docs = reader.load_data()
    text = "\n\n".join(d.text for d in docs if d.text)

    if ext == ".pdf" and looks_like_scanned(text, page_count=max(len(docs), 1)):
        logger.info("pdf_appears_scanned_falling_back_to_ocr", extra={"file_name": file_path.name})
        text = ocr_pdf(file_path)

    return text

def index_file(
    uploaded_by: str,
    file_path: Path,
    department_id: int,
    service_id: Optional[int] = None,
    metadata: Optional[dict] = None,
) -> tuple[Optional[BM25Retriever], int, int]:

    ext = file_path.suffix.lower()

    document_id = create_document(
        uploaded_by=uploaded_by,
        filename=file_path.name,
        file_type=ext.lstrip("."),
        department_id=department_id,
        service_id=service_id,
        metadata=metadata,
    )

    text = _extract_text(file_path)
    if not text or not text.strip():
        logger.warning("no_text_extracted", extra={"file_name": file_path.name, "document_id": document_id})
        return bm25_for_department(department_id, service_id), 0, document_id

    parser = SentenceSplitter(
        chunk_size=app_settings.CHUNK_SIZE,
        chunk_overlap=app_settings.CHUNK_OVERLAP,
    )
    nodes = parser.get_nodes_from_documents([LlamaDocument(text=text)], show_progress=False)
    if not nodes:
        return bm25_for_department(department_id, service_id), 0, document_id

    logger.info(
        "document_chunking_started",
        extra={"file_name": file_path.name, "chunk_count": len(nodes), "document_id": document_id},
    )

    for idx, node in enumerate(nodes):
        chunk_text = node.get_content()
        structure_meta = chunk_structure_metadata(chunk_text)
        combined_meta = {**node.metadata, **structure_meta}
        embedding = Settings.embed_model.get_text_embedding(chunk_text)
        save_chunk(
            document_id=document_id,
            chunk_index=idx,
            content=chunk_text,
            metadata=combined_meta,
            embedding=embedding,
            department_id=department_id,
            service_id=service_id,
        )

    update_document_chunk_count(document_id, len(nodes))
    logger.info(
        "document_indexed",
        extra={"file_name": file_path.name, "chunk_count": len(nodes), "document_id": document_id},
    )

    return bm25_for_department(department_id, service_id), len(nodes), document_id
