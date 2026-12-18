# -- steps --
# in main.py:
# 1. get unprocessed text from .pdf/.epub/.txt file, URL/text input
# 2. pass through format-specific extractor by calling extract_pdf() etc. 
# in pipeline.py:
# 3. clean paragraphs and split sentences
# 4. map sentence and section indeces to toc
# 5. fill in metadata
# 6. return final source object

# source -> sections -> paragraphs -> sentences (type text or image)

# todo: assets to base64

from app.clean_text import clean_text
from app.extractors.base import RawSource
from app.schemas import (
    Asset,
    Metadata,
    Sentence,
    Sentences,  # Sentences is the union for type text/image
    Source,
    TableOfContents,
)
from app.split_sentences import split_sentences


# call process_source() on a rawsource and get the processed source back
def process_source(raw: RawSource) -> Source:
    """
    Process a text source after format-specific extraction.
    Clean each paragraph, split the sentences, and index the sections/sentences.
    The processed source gets returned as Source.
    """

    # array assignemnts for toc (sections) and paragraph indexing
    toc: list[TableOfContents] = [] # holds all sections and their start/end index
    sentences: list[Sentences] = [] # holds all paragraphs (type text and image) and their section_id

    # 1st loop: iterate over each section
    for number, section in enumerate(raw.sections, start=1):
        section_id = f"sec-{number}" # e.g. sec-1, shared between toc section and sentences in the section
        start_index = len(sentences) # section starts at the next current index in sentences[]

        sentence_id = 0 # sentence id restarts in every section (sentence index is global)

        # 2nd loop: iterate over every paragraph in a section
        for paragraph in section.sentences:

            # check text or image type

            # images are added in sentences array at the correct reading position linking to their asset_id
            if paragraph.type == "image" and paragraph.asset_id is not None:
                sentences.append(
                    Asset(
                        index=len(sentences), # current index
                        asset_id=paragraph.asset_id, # asset id
                        caption=paragraph.caption, # caption
                        section_id=section_id, # section id
                    )
                )
                continue

            # nested loop:
            # 1. clean text if paragraph is text (normalisation (whitespaces, unicode, etc.))
            # 2. split into clean sentences
            for text in split_sentences(clean_text(paragraph.text or "")):
                sentences.append(
                    Sentence(
                        index=len(sentences),
                        text=text,
                        section_id=section_id,
                        sentence_id=sentence_id,
                    )
                )
                sentence_id += 1

        # after paragraph iterations, add the final section to the toc, and iterate over next section
        toc.append(
            TableOfContents(
                id=section_id,
                title=section.title, # chapters, subchapters, etc.
                level=section.level, # how nested the chapter is
                start_index=start_index, # start index 
                end_index=len(sentences), # end index current index
            )
        )

    # after section iterations, fill in metadata from raw source + sentences array length
    metadata = Metadata(
        title=raw.title,
        author=raw.author,
        cover=raw.cover_asset_id,
        total_sentences=len(sentences),
    )

    # finally return the processed source object
    return Source(metadata=metadata, toc=toc, sentences=sentences, assets=raw.assets)

