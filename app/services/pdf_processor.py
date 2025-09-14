"""
PDF Processing Service
PyMuPDF + LangChain으로 고품질 텍스트 추출 및 청킹
"""
import re
from pathlib import Path
from typing import List, Dict, Any
import fitz  # PyMuPDF
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from app.core.config import settings
from app.core.logging import app_logger


class PDFProcessor:
    """
    Enterprise-grade PDF Processing
    - High-quality text extraction with PyMuPDF
    - Intelligent chunking with overlap
    - Metadata preservation
    - Korean text optimization
    """

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=[
                "\n\n",  # Paragraph breaks
                "\n",    # Line breaks
                "。",    # Korean sentence end
                ". ",    # English sentence end
                "! ",
                "? ",
                " ",     # Word boundaries
                "",      # Character level (fallback)
            ],
        )
        app_logger.info(
            f"📄 PDFProcessor initialized | "
            f"Chunk size: {settings.chunk_size} | "
            f"Overlap: {settings.chunk_overlap}"
        )

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """
        Extract text from PDF with PyMuPDF (fitz)
        Superior Korean text extraction compared to pypdf
        """
        try:
            doc = fitz.open(pdf_path)
            text_content = []

            for page_num, page in enumerate(doc, start=1):
                # Extract text with layout preservation
                text = page.get_text("text")

                # Clean and normalize
                text = self._clean_text(text)

                if text.strip():
                    text_content.append(f"--- Page {page_num} ---\n{text}")

            doc.close()

            full_text = "\n\n".join(text_content)
            app_logger.info(
                f"✅ Extracted {len(full_text)} chars from {pdf_path.name} "
                f"({len(text_content)} pages)"
            )

            return full_text

        except Exception as e:
            app_logger.error(f"❌ PDF extraction failed for {pdf_path}: {e}")
            raise

    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text:
        - Remove excessive whitespace
        - Normalize line breaks
        - Preserve Korean characters
        """
        # Remove multiple spaces
        text = re.sub(r' +', ' ', text)

        # Remove multiple line breaks (keep max 2)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Remove page headers/footers patterns
        text = re.sub(r'페이지\s*\d+\s*/', '', text)
        text = re.sub(r'Page\s*\d+\s*of\s*\d+', '', text)

        return text.strip()

    def process_pdf(self, pdf_path: Path) -> List[Document]:
        """
        Process PDF into LangChain Documents with chunking
        Returns list of Document objects with metadata
        """
        # Extract text
        full_text = self.extract_text_from_pdf(pdf_path)

        # Split into chunks
        chunks = self.text_splitter.split_text(full_text)

        # Create Document objects with metadata
        documents = []
        for idx, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    "source": pdf_path.name,
                    "chunk_id": idx,
                    "total_chunks": len(chunks),
                    "file_path": str(pdf_path),
                }
            )
            documents.append(doc)

        app_logger.info(
            f"📑 Created {len(documents)} document chunks from {pdf_path.name}"
        )

        return documents

    def process_directory(self, directory: Path) -> List[Document]:
        """
        Process all PDFs in directory
        Returns combined list of Document objects
        """
        all_documents = []
        pdf_files = list(directory.glob("*.pdf"))

        if not pdf_files:
            app_logger.warning(f"⚠️ No PDF files found in {directory}")
            return all_documents

        app_logger.info(f"🔄 Processing {len(pdf_files)} PDF files...")

        for pdf_path in pdf_files:
            try:
                documents = self.process_pdf(pdf_path)
                all_documents.extend(documents)
            except Exception as e:
                app_logger.error(
                    f"❌ Failed to process {pdf_path.name}: {e}"
                )
                continue

        app_logger.info(
            f"✅ Total processed: {len(all_documents)} document chunks "
            f"from {len(pdf_files)} PDFs"
        )

        return all_documents

    def get_document_stats(self, documents: List[Document]) -> Dict[str, Any]:
        """Get statistics about processed documents"""
        if not documents:
            return {"total_chunks": 0, "files": {}}

        stats = {
            "total_chunks": len(documents),
            "files": {},
        }

        for doc in documents:
            source = doc.metadata["source"]
            if source not in stats["files"]:
                stats["files"][source] = {
                    "chunks": 0,
                    "total_chars": 0,
                }

            stats["files"][source]["chunks"] += 1
            stats["files"][source]["total_chars"] += len(doc.page_content)

        return stats


# Singleton instance
pdf_processor = PDFProcessor()
