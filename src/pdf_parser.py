from pathlib import Path


def parse_pdf(pdf_path: str | Path) -> str:
    """
    Convert a PDF file to markdown text.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Markdown text extracted from the PDF.
    """
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"File is not a PDF: {pdf_path}")

    import pymupdf4llm  # Lazy import to avoid slow startup
    markdown_text = pymupdf4llm.to_markdown(str(pdf_path))
    return markdown_text
