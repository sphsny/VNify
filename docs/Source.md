# Source Architecture
design before implementation; subject to change

## Supported file types
- raw text / .txt
- url fetching (html)
- .epub
- .pdf

## Python Libraries
- sentence splitting/formatting: pysbd + custom rules
- EPUB: EbookLib, BeautifulSoup4
- PDF: PyMuPDF
- URL: trafilatura, httpx

## Steps
```
pipeline.py         # entry point, applied steps & mapping for every source type

extractors/         # format specific text processing, clean up, toc
    text.py
    epub.py
    url.py
    pdf.py
    base.py         # shared base extractor

clean_text.py       # text normalisation (whitespaces, unicode, etc.)

split_sentences.py  # sentence splitting & index mapping

```

## Data Models

### Backend Response
- /import/text, /import/URL etc. returns the source after the imported text has been processed
- JSON format, pydantic validation
- backend schema source.py + matching typescript interface source.ts
- test endpoints in http://localhost:8000/docs#/

```
source.py
    metadata:
        title,
        author,
        cover,
        totalSentences

    toc:
        id,
        title,
        level,              # nested chapters (chapter, subchapter, ...)
        startIndex,         # index where a chapter begins
        endIndex            # index where a chapter ends

    sentences:
    type "text"
        index,
        type,
        text,
        sectionId,          # which chapter the sentences belong to
        sentenceId          # sentences within the chapter

    type "image"
        assetId,
        caption?,
        sectionId

    assets:
        assetId,
        type,               # images
        data
```

## Source adjustments
- source kept in React state until saving on ImportPage
- edit metadata (title, author, cover)
- rename TOC, delete sections
- convert assets to Blobs
- re-index and then save

### IndexedDB
- stores source locally in IndexedDB via [Dexie.js](https://dexie.org/)
- split into object stores:
```
source:                     # loaded in library
    id,
    metadata,
    currentSentenceIndex,   # position
    lastReadAt,
    createdAt,

sourceContent:              # loaded upon reading
    sourceId,
    toc[],
    sentences[]

assets:
    [sourceId, assetId],
    Blob                    # base64 conversion for images

# O(1) lookups in sentence array for user interactions

bookmarks:                  # save to jump to a position quickly
    id,
    [sourceId+sentenceIndex]

highlights:                 # highlight a section in the text
    id,
    [sourceId+sentenceIndex],
    startOffset,
    endOffset

notes:                      # add a note to a section in the text
    id,
    [sourceId+sentenceIndex],
    startOffset,
    endOffset
    note

pin:                        # pin sentences/images
    id,
    [sourceId+sentenceIndex],
    active
```

### LocalStorage
- hold `activeSourceId` for displaying active source in reader

## Reader Text Box
- CSS for sentence wrapping to ensure text renders correctly on different fonts, text sizes, viewport width, etc.
- sentences displayed line by line, waiting for user interaction at commas, tracked via react state in chunks, lineIndex for each sentenceId
- reading progress: sourceId+currentSentenceIndex (currentSentenceIndex + 1 / totalSentences = % (because sentenceIndex starts at 0))
- active section: startIndex <= currentIndex <= endIndex
- ADV, single line; NVL, stacked lines with vn-past; backlog, scrollable lines
- sentences with type image hide the textbox/lines temporarily and display the image in the middle of the screen; if available, caption renders under the image
- no active text source displays placeholder sentences
- opening a source sets index and seen to source.currentSentenceIndex

## Library
- current date upon import
- last accessed date upon reading
- display bookmarks, highlights, notes of a source