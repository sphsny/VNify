# pydantic models https://fastapi.tiangolo.com/tutorial/request-form-models/
# configdict https://pydantic.dev/docs/validation/latest/concepts/alias/
# discriminator https://pydantic.dev/docs/validation/latest/concepts/unions/#discriminated-unions

# tutorial: https://www.youtube.com/watch?v=9GHxnttXxrA

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from pydantic.alias_generators import to_camel

# schemas shown in http://localhost:8000/docs#/
# architecture in docs/Source.md
# pydantic models for field validation

class SourceModel(BaseModel):
    """
    Base that every other model inherits from.
    Python snake_case converts to camelCase in the JSON so it matches TypeScript.
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Metadata(SourceModel):
    """
    Source metadata: title, author, cover, total sentences.
    """

    title: str
    author: str = "" # text files have none by default
    cover: str | None = None # assetId if available
    total_sentences: int


class TableOfContents(SourceModel):
    """
    Table of contents: nested sections and start/end index.
    """

    id: str
    title: str
    level: int = 1 # nested chapters (chapter, subchapter, ...)
    start_index: int # index where a chapter begins
    end_index: int # index where a chapter ends


class Sentence(SourceModel):
    """
    Sentences within a text source, mapped to their section/chapter.
    """

    index: int
    type: Literal["text"] = "text"
    text: str
    section_id: str # which chapter the sentences belong to
    sentence_id: int # sentences within the chapter


class Asset(SourceModel):
    """
    Images within a text source, mapped to their section/chapter.
    """

    index: int
    type: Literal["image"] = "image"
    asset_id: str
    caption: str | None = None
    section_id: str


# both treated as sentence in the reader based on type
Sentences = Annotated[Sentence | Asset, Field(discriminator="type")]


class AssetData(SourceModel):
    """
    Base-64 encoded binary assets, used for images/cover. Base-64 because JSON can only hold text.
    """

    mime_type: str # e.g. image/png
    data: str # image as bytes (base64 text)


class Source(SourceModel):
    """
    A processed text source, ready to preview, store and read.
    Metadata, TOC, sentences, encoded assets.
    """

    metadata: Metadata
    toc: list[TableOfContents] = Field(default_factory=list)
    sentences: list[Sentences] = Field(default_factory=list)
    assets: dict[str, AssetData] = Field(default_factory=dict)


# raw text import
class TextImport(BaseModel):
    """
    The raw text pasted into the import page.
    """

    text: str = Field(min_length=1, max_length=3000000) # just the pasted text, up to 3 mil chars


# url import
class URLImport(BaseModel):
    """
    The address of a web page pasted into the import page.
    """

    url: HttpUrl # pydantic HTTP validation, TLD and host required https://pydantic.dev/docs/validation/1.10/usage/types/#urls
