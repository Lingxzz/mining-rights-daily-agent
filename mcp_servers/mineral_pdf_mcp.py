import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from schemas.resource import ResourceEstimate, ResourceExtraction
from services.config import get_settings
from services.logging import get_logger

FastMCPClass: Any
try:
    from mcp.server.fastmcp import FastMCP as FastMCPClass
except Exception:  # pragma: no cover
    FastMCPClass = None

logger = get_logger(__name__)


class OCRProvider:
    async def extract_text(self, pdf_bytes: bytes) -> str:
        return ""


@dataclass(frozen=True)
class PDFResourceExtractor:
    ocr_provider: OCRProvider | None = None

    async def extract_resources(self, pdf_url: str) -> dict[str, object]:
        try:
            pdf_bytes = await self._load_pdf(pdf_url)
            text = self._extract_with_pymupdf(pdf_bytes) or self._extract_with_pdfplumber(pdf_bytes)
            method = "pymupdf/pdfplumber"
            if not text and self.ocr_provider:
                text = await self.ocr_provider.extract_text(pdf_bytes)
                method = "ocr"
            return self.extract_from_text(text, pdf_url, method).model_dump()
        except Exception as exc:
            logger.warning("pdf_extract_failed", pdf_url=pdf_url, error=str(exc))
            return ResourceExtraction(
                indicated_resources=ResourceEstimate(),
                inferred_resources=ResourceEstimate(),
                source_url=pdf_url,
                extraction_method="unavailable",
                confidence=0.0,
            ).model_dump()

    @staticmethod
    def extract_from_text(text: str, source_url: str, method: str) -> ResourceExtraction:
        indicated = PDFResourceExtractor._estimate_for("indicated", text)
        inferred = PDFResourceExtractor._estimate_for("inferred", text)
        confidence = (
            0.85
            if indicated.tonnage != "Not disclosed" or inferred.tonnage != "Not disclosed"
            else 0.25
        )
        return ResourceExtraction(
            indicated_resources=indicated,
            inferred_resources=inferred,
            source_url=source_url,
            extraction_method=method,
            confidence=confidence,
        )

    async def _load_pdf(self, pdf_url: str) -> bytes:
        if pdf_url.startswith("file://"):
            return Path(pdf_url.removeprefix("file://")).read_bytes()
        if pdf_url.startswith("mock://"):
            return self._mock_pdf_text(pdf_url).encode()
        async with httpx.AsyncClient(timeout=get_settings().request_timeout_seconds) as client:
            response = await client.get(pdf_url, follow_redirects=True)
            response.raise_for_status()
            return response.content

    @staticmethod
    def _extract_with_pymupdf(pdf_bytes: bytes) -> str:
        if not pdf_bytes.startswith(b"%PDF"):
            return pdf_bytes.decode(errors="ignore")
        import fitz

        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
            return "\n".join(page.get_text() for page in document)

    @staticmethod
    def _extract_with_pdfplumber(pdf_bytes: bytes) -> str:
        if not pdf_bytes.startswith(b"%PDF"):
            return pdf_bytes.decode(errors="ignore")
        import io

        import pdfplumber

        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)

    @staticmethod
    def _estimate_for(category: str, text: str) -> ResourceEstimate:
        pattern = re.compile(
            rf"{category}[^.\n]*?(?P<tonnage>\d+(?:\.\d+)?\s*(?:Mt|million tonnes|kt))"
            rf"[^.\n]*?(?P<grade>\d+(?:\.\d+)?\s*%?\s*(?:Li2O|lithium|Cu|Ni|Au))"
            rf"[^.\n]*?(?P<metal>\d+(?:\.\d+)?\s*(?:kt|t|tonnes|Moz))",
            re.IGNORECASE,
        )
        match = pattern.search(text)
        if not match:
            return ResourceEstimate()
        return ResourceEstimate(
            tonnage=match.group("tonnage"),
            grade=match.group("grade"),
            metal_content=match.group("metal"),
        )

    @staticmethod
    def _mock_pdf_text(pdf_url: str) -> str:
        return (
            f"NI 43-101 technical report for {pdf_url}. "
            "Indicated mineral resources total 78.2 Mt at 1.18% Li2O containing 923 kt LCE. "
            "Inferred mineral resources total 36.4 Mt at 1.05% Li2O containing 382 kt LCE."
        )


mcp: Any | None = FastMCPClass("mineral-pdf-mcp") if FastMCPClass is not None else None
_extractor = PDFResourceExtractor()


async def extract_resources(pdf_url: str) -> dict[str, object]:
    return await _extractor.extract_resources(pdf_url=pdf_url)


if mcp is not None:
    mcp.tool()(extract_resources)


if __name__ == "__main__" and mcp is not None:
    mcp.run()
