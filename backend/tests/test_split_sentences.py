# split_sentences test
# input: one paragraph -> output: clean paragraph for textbox display
# run with "uv run pytest tests/test_split_sentences.py -v" (-v displays output)

# pipeline:
#   1. extractors/ - text extraction into sections and paragraphs
#   2. clean_text.py - cleaning each paragraph                      
#   3. split_sentences.py - split sentences in the paragraph       <-- tested here

import pytest

from app.split_sentences import split_sentences

# two sample paragraphs that are passed on from clean_text taken from https://fatestaynight.vnovel.org/prologue/1
PARAGRAPH_1 = (
    "It was a thrust like lightning. "
    "A spearhead thrust to pierce my heart. "
    "Trying to dodge it would be useless. "
    "Being lightning, it’s invisible to the human eye."
)

PARAGRAPH_2 = (
    "But… "
    "The lightning that tries to pierce me… "
    "…Is repelled by the moonlight that tries to save me."
)

# run split_sentences on first paragraph
def test_first_paragraph():
    assert split_sentences(PARAGRAPH_1) == [
        "It was a thrust like lightning.",
        "A spearhead thrust to pierce my heart.",
        "Trying to dodge it would be useless.",
        "Being lightning, it’s invisible to the human eye.",
    ]

def test_second_paragraph():
    assert split_sentences(PARAGRAPH_2) == [
        "But…",
        "The lightning that tries to pierce me…",
        "…Is repelled by the moonlight that tries to save me."
    ]


def test_both_paragraphs_in_reading_order():
    # split each paragraph, one after another, into one list with global sentence index
    sentences = []
    for paragraph in [PARAGRAPH_1, PARAGRAPH_2]:
        sentences.extend(split_sentences(paragraph))

    assert len(sentences) == 7
    assert sentences[0] == "It was a thrust like lightning." # first
    assert sentences[-1] == "…Is repelled by the moonlight that tries to save me." # last


# input, expected pair test
CASES = [
        ("", []), # empty paragraph -> no sentences

        ("Just one sentence.", ["Just one sentence."]), # nothing to split

        ("That's the best. Right?", ["That's the best.", "Right?"]), # sentence is split despite best ending with st.
         
        ("See e.g. the next page.", ["See e.g. the next page."]), # not split on the abbrevation e.g.

        ("It was £5.50, I think.", ["It was £5.50, I think."]), # no split inside a number
        
        ("it ends. but it doesn't split!", ["it ends. but it doesn't split!"]), # sentence splitting needs capital letter

        ("(Keep the brackets.) (Alright?)", ["(Keep the brackets.)", "(Alright?)"]) # brackets kept
]

@pytest.mark.parametrize("original, split", CASES)
def test_split_sentences(original, split):
    assert split_sentences(original) == split