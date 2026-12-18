# pipeline test
# input: raw RawSource -> output: processed Source
# run with "uv run pytest tests/test_pipeline.py -v" (-v displays output)

# passed all tests -> base pipeline works, and returns correctly formatted, cleaned & split Source

from app.extractors.base import RawParagraph, RawSection, RawSource
from app.pipeline import process_source
from app.schemas import AssetData


# a single sentence in a paragraph
def text(paragraph: str) -> RawParagraph:
    return RawParagraph(type="text", text=paragraph)

# sentences union from schemas, either text or None for images
def texts(source) -> list[str | None]:
    return [unit.text if unit.type == "text" else None for unit in source.sentences]

# sample text: The Count of Monte Cristo, Alexandre Dumas (public domain)
# https://www.gutenberg.org/cache/epub/1184/pg1184-images.html#vol1

"""
level 1  VOLUME ONE                           start 0, end 0   (empty)
level 2    Chapter 1. Marseilles—The Arrival  index 0–2        2 sentences + 1 image
level 2    Chapter 2. Father and Son          index 3–6        4 sentences
"""

# RawSource data object, runs through the pipeline and returns Source
SOURCE_1 = RawSource(
    title="The Count of Monte Cristo",
    author="Alexandre Dumas",
    cover_asset_id="cover",
    sections=[
        RawSection(
            title="VOLUME ONE",
            level=1),

        RawSection(
            title="Chapter 1. Marseilles—The Arrival",
            level=2,
            sentences=[
                text(
                    "On the 24th \n\n\n\nof February, 1815, the look-out at Notre-Dame de la Garde signalled "
                    "the three-master, the Pharaon \tfrom Smyrna, Trieste, and Naples.       \r\n"
                ),

                RawParagraph(type="image", asset_id="img-0023m", caption="Illustration: Edmond Dantès"),

                text(
                    "As usual, a pilot put off immediately, and rounding the Château d’If, "
                    "got on board the vessel between Cape Morgiou and Rion island."
                ),
            ],
        ),

        RawSection(
            title="Chapter 2. Father and Son",
            level=2,
            sentences=[
                text(
                    "We will leave Danglars struggling with the demon of hatred, and endeavoring to insinuate "
                    "in the ear of the shipowner some evil suspicions against his comrade, and follow Dantès, "
                    "who, after having traversed La Canebière, took the Rue de Noailles, and entering a small "
                    "house, on the left of the Allées de Meilhan, rapidly ascended four flights of a dark "
                    "staircase, holding the baluster with one hand, while with the other he repressed the "
                    "beatings of his heart, and paused before a half-open door, from which he could see the "
                    "whole of a small room. "
                ),

                text("   \n  "), # disappears
                
                text(
                    "This room was occupied by Dantès’ father. "
                    "The news of the arrival of the Pharaon had not yet reached the old man, who, mounted on "
                    "a chair, was amusing himself by training with trembling hand the nasturtiums and sprays "
                    "of clematis that clambered over the trellis at his window. "
                    "Suddenly, he felt an arm thrown around his body, and a well-known voice behind him "
                    "exclaimed, “Father—dear father!”"
                ),
            ],
        ),
    ],
    assets={
        "cover": AssetData(mime_type="image/png", data="base64encodedstring"),
        "img-0023m": AssetData(mime_type="image/jpg", data="base64encodedstring"),
    },
)

# exptected return, whitespaces and so on get cleaned, accents/characters stay, sentence split correctly on their endings
EXPECTED = [
    # sec-1 VOLUME ONE: nothing
    # sec-2 Chapter 1
    ("On the 24th of February, 1815, the look-out at Notre-Dame de la Garde signalled the three-master, "   # 0
    "the Pharaon from Smyrna, Trieste, and Naples."),                                                    
    None,                                                                                                   # 1 (image)
    ("As usual, a pilot put off immediately, and rounding the Château d’If, got on board the vessel "       # 2
    "between Cape Morgiou and Rion island."),                                                            
    # sec-3 Chapter 2
    ("We will leave Danglars struggling with the demon of hatred, and endeavoring to insinuate in the ear " # 3
    "of the shipowner some evil suspicions against his comrade, and follow Dantès, who, after having "
    "traversed La Canebière, took the Rue de Noailles, and entering a small house, on the left of the "
    "Allées de Meilhan, rapidly ascended four flights of a dark staircase, holding the baluster with one "
    "hand, while with the other he repressed the beatings of his heart, and paused before a half-open "
    "door, from which he could see the whole of a small room."),                                           
    "This room was occupied by Dantès’ father.",                                                            # 4
    ("The news of the arrival of the Pharaon had not yet reached the old man, who, mounted on a chair, "    # 5
    "was amusing himself by training with trembling hand the nasturtiums and sprays of clematis that "
    "clambered over the trellis at his window."),                                                        
    ("Suddenly, he felt an arm thrown around his body, and a well-known voice behind him exclaimed, "       # 6
    "“Father—dear father!”"),                                                                            
]

# metadata: title, author, cover, and total_sentences
def test_metadata():
    source = process_source(SOURCE_1)

    assert source.metadata.title == "The Count of Monte Cristo"
    assert source.metadata.author == "Alexandre Dumas"
    assert source.metadata.cover == "cover"
    assert source.metadata.total_sentences == 7 # 6 sentences + 1 image


# processed text matches the expected output
def test_processing():
    source = process_source(SOURCE_1)

    assert texts(source) == EXPECTED


# global sentence index matches sentences -> also confirms sentence_id restarts in every section and images are in correct reading order
def test_sentence_indexing():
    source = process_source(SOURCE_1)

    # loop over every sentence in sentences[]
    for position, sentence in enumerate(source.sentences):
        assert sentence.index == position # compare assigned index to array position

# TOC starts and ends correctly, chapter sections/names match
def test_toc_start_and_end_index():
    source = process_source(SOURCE_1)

    # id, title, level, start_index, end_index
    assert [(s.id, s.title, s.level, s.start_index, s.end_index) for s in source.toc] == [
        ("sec-1", "VOLUME ONE", 1, 0, 0), # just a header
        ("sec-2", "Chapter 1. Marseilles—The Arrival", 2, 0, 3), # 3 sentences
        ("sec-3", "Chapter 2. Father and Son", 2, 3, 7), # 4 sentences
    ]

# sentences belong to their correct section
def test_sentences_match_sections():
    # sentences[start_index:end_index] equal the sentences
    source = process_source(SOURCE_1)

    # for the belonging section
    for section in source.toc:
        # loop over every sentence in sentences in that index range
        for sentence in source.sentences[section.start_index:section.end_index]:
            assert sentence.section_id == section.id # compare their section_ids

# images are mapped correctly
def test_image_matches_position():
    source = process_source(SOURCE_1)
    image = source.sentences[1] # that's where the image is (None)

    assert image.type == "image"
    assert image.asset_id == "img-0023m"
    assert image.caption == "Illustration: Edmond Dantès"
    assert image.section_id == "sec-2"
    assert "img-0023m" in source.assets

# empty sources don't return anything
def test_empty_source():
    source = process_source(RawSource(title="Empty"))

    assert source.metadata.total_sentences == 0
    assert source.toc == []
    assert source.sentences == []