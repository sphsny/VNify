##########################
#### 2. Text Cleaning ####
##########################

# assumptions: english language

# remove noise in text that are kept after raw extraction such as unicode invisible formatting characters

# references:
# full example pipeline: https://pythonguides.com/remove-unicode-characters-in-python/
# invisible unicode chars + unicode normalisation: https://thetexttool.com/blog/remove-invisible-unicode-characters
# unicode character categories https://www.compart.com/en/unicode/category
# regex guide e.g. removing special characters, extracting text https://www.geeksforgeeks.org/python/text-preprocessing-in-python-using-regex/
# regex practice https://tarclog.com/en/posts/038_python_regex_text_cleaning/
# unicode hidden characters: https://shoresh.dev/unicode-lookalikes.html
# more unicode hidden characters, unicode normalisation, tests: https://unicodefyi.com/guide/unicode-authentication/

import unicodedata


# runs on every paragraph after format-specific text extraction
def clean_text(text: str) -> str:
    """
    Normalise text for the next sentence splitting stage and to ensure
    clean textbox display (no hidden characters that break the sentences)
    """
    
    # normalise unicode to NFC to keep text as unaltered as possible, e.g. accents are kept: https://apxml.com/courses/how-to-build-a-large-language-model/chapter-7-data-cleaning-preprocessing-pipelines/text-normalization-methods
    text = unicodedata.normalize("NFC", text)

    # remove hidden whitespaces/separators using unicode categories
    text = "".join(
        "" if unicodedata.category(ch) in ("Cf", "Co", "Cs") # Cf -> remove invisible formatting (soft hyphen, zero width space, BOM)
        else " " if unicodedata.category(ch) in ("Cc", "Zs") # Cc and Zs -> space for control/space characters
        else ch
        for ch in text
    )

    return " ".join(text.split()) # remove any produced whitespaces and return cleaned paragraph

# tests in tests/test_clean_text.py