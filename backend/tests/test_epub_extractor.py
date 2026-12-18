# extraction/epub test
# run with "uv run pytest tests/test_epub_extractor.py -v"

# pipeline:
#   1. extractors/ - text extraction into sections and paragraphs   <-- tested here for EPUB
#   2. clean_text.py - cleaning each paragraph
#   3. split_sentences.py - map paragraphs to sentences

from pathlib import Path

import pytest

from app.extractors.epub import extract_epub

# sample book: Project Gutenberg edition of Crime and Punishment (public domain),
# also compared against the file on my device, printing direct output, and the ImportPage preview!
SAMPLE = Path(__file__).parent / "sources" / "gutenberg.epub"
SAMPLE_FILE = "gutenberg.epub"


# arrange fixture, load the sample epub as raw bytes https://docs.pytest.org/en/stable/how-to/fixtures.html
@pytest.fixture
def epub_file() -> bytes:
    return SAMPLE.read_bytes()


# get title and author from metadata
def test_metadata(epub_file):
    raw = extract_epub(epub_file, SAMPLE_FILE)
    assert (raw.title, raw.author) == ("Crime and Punishment", "Fyodor Dostoyevsky")


# toc made of sections, subchapters get a higher level
def test_sections(epub_file):
    raw = extract_epub(epub_file, SAMPLE_FILE)

    # total sections
    assert len(raw.sections) == 52

    # first section title is correct and level 1
    assert raw.sections[1].title == "TRANSLATOR’S PREFACE"
    assert raw.sections[4].level == 1

    # section is level 1
    assert raw.sections[3].title == "PART I"

    # sub-section is level 2
    assert raw.sections[4].title == "CHAPTER I"
    # this book's toc.ncx is flat: PART I and CHAPTER I are siblings, EPILOGUE is the only nested entry
    assert raw.sections[49].title == "I"
    assert raw.sections[49].level == 2


# paragraphs belonging to a section, in reading order
def test_paragraphs(epub_file):
    raw = extract_epub(epub_file, SAMPLE_FILE)

    # section 'part I' has no paragraphs
    empty = raw.sections[3]
    assert len(empty.sentences) == 0 # 0 paragraphs

    # section 'part I chapter I' matches paragraphs
    chapter = raw.sections[4]
    assert len(chapter.sentences) == 52 # total paragraphs
    # begins with "On an exceptionally hot evening"
    assert chapter.sentences[0].text.split()[:5] == ["On", "an", "exceptionally", "hot", "evening"]

# TODO: many more tests...