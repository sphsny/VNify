# Ebooklib library https://pypi.org/project/EbookLib/, under AGPL licence (can be used because this project is open-source) https://socket.dev/glossary/agpl
# official documentation https://docs.sourcefabric.org/projects/ebooklib/en/latest/tutorial.html#samples
# image to a base64 string and back: https://www.geeksforgeeks.org/python/python-convert-image-to-string-and-vice-versa/

# info on epub format https://epublys.com/what-is-epub
# - XHTML files - the text content, typically one file per chapter - Standard HTML with an XHTML doctype
# - Images - cover art, inline illustrations (JPEG, PNG, SVG, GIF; WebP supported in EPUB 3)
# - content.opf/package.opf - the manifest: every file in the book, defines the reading order (spine), and stores all metadata: title, author, language, publisher, date, ISBN
# - nav.xhtml (EPUB 3) or toc.ncx (EPUB 2) - navigation document for building chapter list and jumping between sections
# - mimetype - single-line file containing application/epub+zip - must be the first, uncompressed file in the ZIP to identify the format before parsing anything else

# rename the .epub to .zip and you get several files https://andrew-muller.medium.com/getting-text-from-epub-files-in-python-fbfe5df5c2da
# text is stored inside html tags, similar to a website (-> BeautifulSoup library)
# contents broken up into: toc, covers, copyright pages, etc.

# assets https://www.rahatt.co/blog/ebook-images-best-practices
# images referenced in content, declared in the OPF manifest with id, href and media-type, and they have alt texts (sometimes missing) https://bookkraftai.com/epub-images 

# document for creation of epub https://deepwiki.com/aerkalov/ebooklib/7.1-basic-epub-creation
# chapters as EpubHtml objects with file_name and title, e.g. "Introduction", "intro.xhtml"
# content set with c.content/c.set_content, as HTML doc or HTML fragments/tags
# EpubItem subclasses to create book object: EpubHtml (HTML chapters), EpubImage (Image files), EpubNcx/EpubNav (epub2/epub3 navigation)
# TOC defined as book.toc and contains either epub.Link(href, title, uid) or epub.Section(title) + subchapter references
# navigation files required, EpubNcx: toc.ncx / EpubNav: nav.xhtml
# spine: linear reading order, e.g. book.spine = ["nav", c1, c2]

# more on epub file splitting https://dev.to/linmingren/how-to-split-an-epub-collection-into-individual-books-597h
# mimetype is the first file containing application/epub+zip
# content.opf -> metadata and resources manifest, toc.ncx -> toc with navPoints

# BeautifulSoup tutorial https://www.tutorialspoint.com/beautiful_soup/beautiful_soup_find_parent_method.htm

# on XHTML, tags, and links https://www.jedisaber.com/eBooks/formatsource.shtml

# to get content from the items, use .get_content() and .get_body_content(), returning strings in HTML format

# get specific text within tag e.g. soup.find_all(‘p’) (all text without titles, images, metadata)
# get all text via soup.text or return soup.text.replace(‘\n’, ‘ ‘).strip()

# assets not handled yet (need a helper for base64 and all that)

# special cases/considerations:
#    c2 = epub.EpubHtml(title="About this book", file_name="about.xhtml")
#    c2.content = "<h1>About this book</h1><p>Helou, this is my book! There are many books, but this one is mine.</p>"
# h1 in content is repeating the title


import io
from pathlib import Path

from bs4 import BeautifulSoup
from ebooklib import epub

from .base import RawParagraph, RawSection, RawSource


def extract_epub(data: bytes, filename: str) -> RawSource:
    """
    Extract metadata, sections and text from an EPUB file, and return it as RawSource.
    Load Book -> Get Metadata -> Get Navigation (TOC links) -> 4. Get each Section's Paragraphs (XHTML files)
    """

    # --------- 1. LOAD BOOK ---------
    # load book into ebooklib, from file like object, data not stored on backend https://docs.sourcefabric.org/projects/ebooklib/en/latest/tutorial.html, book = EpubBook instance, gets book.toc and book.spine objects
    book = epub.read_epub(io.BytesIO(data)) # epub passed as bytes from main.py from extracted = extract_epub(data, filename)

    # --------- 2. GET METADATA ---------

    assets = {} # TODO: will hold assets

    # title, author, cover https://docs.sourcefabric.org/projects/ebooklib/en/latest/tutorial.html#reading-epub
    # list of (value, attributes) tuples, e.g. [("Title", {})], get the first item of each

    title = book.get_metadata("DC", "title")
    title = title[0][0] if title else Path(filename).stem # if no title, use filename

    author = book.get_metadata("DC", "creator")
    author = author[0][0] if author else "" # if no author, ""

    # TODO: handle cover asset
    cover_asset_id = None

    # --------- 3. LOOP OVER EACH SECTION + THEIR SENTENCES ---------

    # the HTML tags that have sentences
    BLOCKS = ("p", "li", "blockquote", "pre")
    
    # sections: list[sections], RawSection: title, level, sentences[]
    sections = [] # final toc
    starts = {} # {file: {start: index}} where file = each XHTML content file, start = each section's starting index

    # book.spine: every content file in real reading order

    # book.toc gets toc as nav files, NCX/nav.xhtml -> same object, either Section (has subchapters) or Link (no subchapters), normalise both to return list of (link, level)
    for entry in book.toc:
        if isinstance(entry, tuple): # e.g. (epub.Section("Introduction"), (c1, c2)) -> links to subchapters
            parent, children = entry # unpacking the tuple into chapter and subchapters
            links = [(parent, 1)] + [(child, 2) for child in children] # [('EPILOGUE', 1), ('I', 2), ('II', 2)]
        else: # epub.Link("intro.xhtml", "Introduction", "intro") -> no subchapters
            links = [(entry, 1)] # [('CHAPTER I', 1)]
        
        # link = "file.xhtml#id", level = the mapping child/subchapters
        for link, level in links:
            xhtml_file, _, id = link.href.partition("#") # split the "file.xhtml#id" on # into file and id
            starts.setdefault(xhtml_file, {})[id] = len(sections) # for each xhtml_file, create the corresponding file/starts dictionary, and put into starts
            sections.append(RawSection(title=link.title, level=level)) # fill in the RawSections

    # iterate through each XHTML file (chapters + text content) and for each section, fill in their sentences[], the sections starts are inside html like (<div id>) or (<h3 id>)
    for xhtml_file, start_id in starts.items():
        item = book.get_item_with_href(xhtml_file) # get the body from the the section's linked XHTML chapter
        if item is None: # skip if no section file
            continue

        # get everything in the body tag and parse the HTML with BeautifulSoup
        soup = BeautifulSoup(item.get_body_content(), "html.parser")

        for br in soup.find_all("br"): # replace <br> line breaks with white spaces so words are separated
            br.replace_with(" ")

        current = start_id.get("") # current section from toc href #id, if no id -> the whole file is the section

        # iterate through all HTML tags, each can have an id (linking HTML attribute) e.g. <div id="123">
        for tag in soup.find_all(True):
            start = start_id.get(tag.get("id")) # None when tag without id or id doesn't start a section

            # the section start, at the corresponding <tag id> pair
            if start is not None:
                current = start

            # skip if None, headings (repeats the section title), and blocks nested in another block (e.g. <i>, <b>, <li>/<ol>, <a> etc. inside <p>/BLOCKS) 
            if current is None or tag.name not in BLOCKS or tag.find_parent(BLOCKS):
                continue

            # skip when a hrefs matches links, preventing chapter titles being saved as text
            links = tag.find_all("a")
            if links and "".join(a.get_text() for a in links).split() == tag.get_text().split():
                continue

            # get_text on each tag like <p> preserving full paragraphs -> sentences: type (text, image), text, asset_id, caption
            text = " ".join(tag.get_text().split()) # join the whitespaces
            if text:
                sections[current].sentences.append(RawParagraph(type="text", text=text)) # add sentences to their belonging section until no text until no tags until no starts

            # TODO: handle sentence type image assets

    # --------- 4. RETURN SOURCE (TITLE, AUTHOR, COVER, TOC, ASSETS) ---------

    return RawSource(
        title=title,
        author=author,
        cover_asset_id=cover_asset_id,
        sections=sections,
        assets=assets)

#    for nav in book.get_items_of_type(ebooklib.ITEM_NAVIGATION): # TOC as navigation files, NCX (epub 2)/nav.xhtml (epub 3)
#     for content in book.get_items_of_type(ebooklib.ITEM_DOCUMENT): # HTML/XHTML chapters + text content