# Ebooklib library https://pypi.org/project/EbookLib/, under AGPL licence (can be used because this project is open-source) https://socket.dev/glossary/agpl
# official documentation https://docs.sourcefabric.org/projects/ebooklib/en/latest/tutorial.html#samples
# image to a base64 string and back: https://www.geeksforgeeks.org/python/python-convert-image-to-string-and-vice-versa/

# info on epub format https://epublys.com/what-is-epub
# - XHTML files — the text content, typically one file per chapter - Standard HTML with an XHTML doctype
# - CSS stylesheets — typography, spacing, colors
# - Images — cover art, inline illustrations (JPEG, PNG, SVG, GIF; WebP supported in EPUB 3)
# - content.opf (or package.opf) — the manifest: every file in the book, defines the reading order (spine),
#   and stores all metadata: title, author, language, publisher, date, ISBN
# - nav.xhtml (EPUB 3) or toc.ncx (EPUB 2) — the navigation document - for building chapter list and jumping between sections
# - mimetype — single-line file containing application/epub+zip - must be the first, uncompressed file in the ZIP to identify the format before parsing anything else.

import io
from pathlib import Path

import ebooklib
from ebooklib import epub

from ..schemas import AssetData
from .base import RawParagraph, RawSection, RawSource

def extract_epub(data: bytes, filename: str) -> RawSource:
    """
    Extract metadata, sections and text from an EPUB file, and return it as RawSource.
    """

    # get metadata: identifier, title, language, author

    # assets https://www.rahatt.co/blog/ebook-images-best-practices
    # cover image usually in properties="cover-image" and 2560 × 1600 px
    # images have alt texts (sometimes missing)
    # every image referenced in content is declared in the OPF manifest with id, href and media-type https://bookkraftai.com/epub-images

    # epub follows HTML format (blocks and headings)
    BLOCKS = ("p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "pre")
    HEADINGS = ("h1", "h2", "h3", "h4", "h5", "h6")

    raise NotImplementedError("EPUB import is not implemented yet.")
