"""
DocumentParser — splits raw text into overlapping chunks for agent processing.
For PDF uploads, extracts text using PyMuPDF (fitz).
"""

import re
from typing import Optional
from fastapi import UploadFile


class DocumentParser:
    def chunk(self, text: str, chunk_size: int = 512, overlap: int = 50) -> list[str]:
        """Split text into overlapping word-level chunks."""
        words = text.split()
        if not words:
            return []

        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            if end == len(words):
                break
            start += chunk_size - overlap

        return chunks

    def clean(self, text: str) -> str:
        """Remove excessive whitespace and normalize line breaks."""
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        return text.strip()

    async def extract_from_upload(self, file: UploadFile) -> str:
        """Extract text from uploaded PDF or TXT file."""
        content = await file.read()

        if file.filename.endswith(".pdf"):
            return self._extract_pdf(content)
        elif file.filename.endswith(".txt"):
            return content.decode("utf-8", errors="ignore")
        else:
            # Try decode as plain text for other formats
            return content.decode("utf-8", errors="ignore")

    def _extract_pdf(self, content: bytes) -> str:
        """Extract text from PDF bytes using PyMuPDF."""
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(stream=content, filetype="pdf")
            pages = [page.get_text() for page in doc]
            return self.clean("\n\n".join(pages))
        except ImportError:
            return "[PyMuPDF not installed — install with: pip install pymupdf]"
        except Exception as e:
            return f"[PDF extraction error: {e}]"