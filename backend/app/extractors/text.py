# TODO: map information from the header, e.g. check if author/title etc. available
# references:
# https://pythonguides.com/convert-multiline-string-to-single-line-python/
# https://agilearn.co.uk/guides/string-processing/recipes/clean-and-normalise-text/
# https://apxml.com/courses/how-to-build-a-large-language-model/chapter-7-data-cleaning-preprocessing-pipelines/text-normalization-methods

import re
from pathlib import Path

from .base import RawSection, RawParagraph, RawSource


# extract text from .txt file, run extract_text, and return raw text source
def extract_txt(data: bytes, filename: str) -> RawSource:
    # decode to UTF-8 to ensure text is readable
    raw_text = data.decode("utf-8") # https://mimo.org/glossary/python/string-decode

    title = Path(filename).stem # name title as filename

    return extract_text(raw_text, title=title)


# extract raw text from .txt or input form box and return raw text source
def extract_text(text: str, title: str = "Untitled") -> RawSource:
    # normalise line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # words that are split across two lines 'li- ke' this are combined to one word 'like'
    text = re.compile(r"([a-z])-\n([a-z])").sub(r"\1\2", text)

    # blocks of multiple sentences, split by empty lines inbetween
    paragraphs = [s for s in text.split("\n\n") if s.strip()]

    # replace whitespace characters with single space re.sub(r"\s+", " ", text).strip()
    paragraphs = [" ".join(p.split()) for p in paragraphs]

    # get sentences and sections* only one level for text (for now)
    sentences = [RawParagraph(type="text", text=s) for s in paragraphs]
    section = RawSection(title=title, level=1, sentences=sentences)

    # return raw source
    return RawSource(title=title, sections=[section])
