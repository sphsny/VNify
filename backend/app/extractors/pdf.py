# PyMuPDF library https://github.com/pymupdf/PyMuPDF

from .base import RawSource


# extract text and assets from .pdf file, return RawSource
def extract_pdf(data: bytes, filename: str) -> RawSource:
    raise NotImplementedError("PDF import is not implemented yet.")
