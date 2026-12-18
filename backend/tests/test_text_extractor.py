# extraction/text test
# run with "uv run pytest tests/test_text_extractor.py -v"

# pipeline:
#   1. extractors/ - text extraction into sections and paragraphs   <-- tested here for TEXT
#   2. clean_text.py - cleaning each paragraph                      
#   3. split_sentences.py - map paragraphs to sentences

from app.extractors.text import extract_text


# call extract_text, return only first list item
def sentence(text: str) -> str:
    return extract_text(text).sections[0].sentences[0].text


# call extract_text, return all list items
def paragraph(text: str) -> list[str]:
    return [p.text for p in extract_text(text).sections[0].sentences]


# word that gets split through line break gets rejoined
def test_rejoin_line_wrapped_word():
    assert sentence("the med-\nication works") == "the medication works"


# keep the real hyphen inside the word
def test_keep_hyphen_inside_line():
    assert sentence("a well-known case") == "a well-known case"


# an empty line between two sentences is a new paragraph
def test_new_paragraph_on_empty_line():
    assert paragraph("First block.\n\nSecond block.") == ["First block.", "Second block."]


# single line break just wraps the sentence, so it stays inside the paragraph
def test_keep_paragraph_on_single_line_break():
    assert paragraph("First line.\nSecond line.") == ["First line. Second line."]


# replace whitespaces with just space
def test_replace_whitespaces():
    assert sentence("a\tword   with\nspaces") == "a word with spaces"


# empty lines/lines with spaces don't create empty paragraphs
def test_drop_empty_paragraphs():
    assert paragraph("\n\nFirst.\n\n\n\n   \n\nSecond.\n\n") == ["First.", "Second."]

