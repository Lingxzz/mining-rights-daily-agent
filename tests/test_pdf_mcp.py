import pytest

from mcp_servers.mineral_pdf_mcp import PDFResourceExtractor


def test_extract_resources_from_text() -> None:
    text = (
        "Indicated mineral resources total 78.2 Mt at 1.18% Li2O containing 923 kt. "
        "Inferred mineral resources total 36.4 Mt at 1.05% Li2O containing 382 kt."
    )
    result = PDFResourceExtractor.extract_from_text(text, "mock://report", "text")

    assert result.indicated_resources.tonnage == "78.2 Mt"
    assert result.inferred_resources.grade == "1.05% Li2O"
    assert result.confidence == 0.85


@pytest.mark.asyncio
async def test_extract_resources_mock_url() -> None:
    result = await PDFResourceExtractor().extract_resources("mock://pilbara")

    assert result["indicated_resources"]["tonnage"] == "78.2 Mt"
    assert result["extraction_method"] == "pymupdf/pdfplumber"


def test_extract_resources_handles_missing_fields() -> None:
    result = PDFResourceExtractor.extract_from_text("No resource table available", "x", "text")

    assert result.indicated_resources.tonnage == "Not disclosed"
    assert result.confidence == 0.25
