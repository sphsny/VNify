# --- Step 1 - Get unprocessed text from file/URL/text (passes through the format specific extractors)

# toc sections and paragraphs

# --- Step 2 - Process the raw text (same for every format)

# for every paragraph in sentences[]

    # clean_text() -> normalisation (whitespaces, unicode, etc.)

    # split_sentences() -> paragraphs to sentences

# --- Step 3 - Fill in Metadata

# title, author, cover from step 1, total sentences from step 2

# --- Step 4 - Return the final Source object

# metadata from step 3
# toc contains all sections, their level, and start/end
# sentences contains the entire text source, including images, each index mapping to a sentence
# assets contains the base64 assets