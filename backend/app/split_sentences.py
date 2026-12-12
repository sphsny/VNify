###############################
#### 3. Sentence Splitting ####
###############################

# sec_id: section (chapter, sub-chapter)
# contains paragraphs (block of sentences)
# sentence_id: global index, each sentence displayed line by line

# runs on every paragraph after clean_text, one sentence becomes one line in the textbox
# assumptions: english language, normalised paragraph

# references:
# regex text preprocessing: https://www.geeksforgeeks.org/python/text-preprocessing-in-python-using-regex/
# re.split and re.VERBOSE: https://docs.python.org/3/library/re.html#re.split

import re

# possible sentence endings, check whether they end in a certain way to split sentences https://so.parthpatel.net/regex/doc/639/lookahead-and-lookbehind
SENTENCE_END = r""" # split when...
    (?:                         # either
        (?<=[.!?…])             # after . ! ? …
        |                       # or
        (?<=[.!?…]["')\]”’])    # after . ! ? … and " ' ) ] ” ’
    )
    \s+                         # space between two sentences
    (?=["'(\[“‘…]*[A-Z0-9])     # ?= next char starts with capital letter or digit, keep " ' ( [ “ ‘ …
"""

# common abbreviations to exclude, that end in a dot and don't end a sentence, just some i found online
ABBREVIATIONS = (
    "mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "prof.", "gen.",
    "no.", "vs.", "etc.", "e.g.", "i.e.", "vol.", "ch.", "fig.",
    "min.", "p.", "pp.", "u.s.", "cont.", "dept.", "a.m.", "p.m."
)


def split_sentences(paragraph: str) -> list[str]:
    """
    Split the cleaned paragraph into sentences that are shown to the reader one by one.
    """

    # split paragraphs at sentence end
    parts = re.split(SENTENCE_END, paragraph, flags=re.VERBOSE) # re.VERBOSE allows for comments inside the r body

    sentences: list[str] = []
    for part in parts:
        # check if sentence ends with one of the abbrevations
        if sentences and sentences[-1].lower().endswith(ABBREVIATIONS):
            sentences[-1] = f"{sentences[-1]} {part}" # extend and continue with sentence
            continue

        sentences.append(part) # add sentence to sentences[]

    # remove empty strings from return like words = [p for p in parts if p] https://pynative.com/python-regex-split/#h-remove-empty-strings-from-the-result
    sentences = [sentences for sentences in parts if sentences] # i wrote this and ran pytest and was surprised this worked, don't ever quiz me on that syntax

    return sentences