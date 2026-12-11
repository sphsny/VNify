# clean_text test
# input: one paragraph -> output: clean paragraph for textbox display
# run with "pytest tests/test_clean_text.py -v" (-v displays output)

# pipeline:
#   1. extractors/ - text extraction into sections and paragraphs
#   2. clean_text.py - cleaning each paragraph                      <-- tested here
#   3. split_sentences.py - map paragraphs to sentences

from pathlib import Path

import pytest

from app.clean_text import clean_text

# original, cleaned
CASES = [

    # invisible unicode characters https://thetexttool.com/blog/remove-invisible-unicode-characters

    # 1. U+200B zero-width space
    ("Chap\u200Bter", "Chapter"),
    ("One.\u200B Two.", "One. Two."),

    # 2. U+200C zero-width non-joiner
    ("zero\u200Cwidth", "zerowidth"),

    # 3. U+200D zero-width joiner
    ("joined\u200Dword", "joinedword"),

    # 4. U+00AD soft hyphen
    ("exam\u00ADple", "example"),

    # 5. U+00A0 non-breaking space
    ("100\u00A0km.", "100 km."),

    # 6. U+FEFF byte order mark
    ("\uFEFFChapter 1", "Chapter 1"),

    # 7. U+200E left-to-right mark
    ("left\u200Emark", "leftmark"),

    # 8. U+200F right-to-left mark
    ("right\u200Fmark", "rightmark"),

    # 9. U+2060 word joiner
    ("no\u2060break", "nobreak"),

    # 10. U+FEFF zero-width no-break space
    ("mid\uFEFFtext", "midtext"),

    # 11. U+2009 thin space
    ("1\u2009000", "1 000"),

    # 12. U+200A hair space
    ("a\u200Ab", "a b"),

    # 13. U+2002 en space
    ("a\u2002b", "a b"),

    # 14. U+2003 em space
    ("a\u2003b", "a b"),

    # 15. U+2007 figure space
    ("1\u2007000", "1 000"),

    # 16. U+2008 punctuation space
    ("a\u2008b", "a b"),

    # 17. U+202F narrow no-break space
    ("Hi\u202F!", "Hi !"),

    # 18. U+2028 line separator
    ("Spread\u2028over separators.", "Spread over separators."),

    # 19. U+2029 paragraph separator
    ("One.\u2029Two.", "One. Two."),

    # 20. U+180E mongolian vowel separator
    ("a\u180Eb", "ab"),

    # accents
    ("Cafe\u0301.", "Café."), # "e" + acute = "é"
    ("Café.", "Café."), # accent stays and doesn't get removed, same with special symbols

    # whitespaces
    ("One.   Two.", "One. Two."), # consecutive whitespaces combine into one
    ("One.\tTwo.", "One. Two."), # tab is replaced by space

    # line breaks within a sentence
    ("A line\nand another.", "A line and another."), # line break replaced by space
]

@pytest.mark.parametrize("original, cleaned", CASES)
def test_clean_text(original, cleaned):
    assert clean_text(original) == cleaned