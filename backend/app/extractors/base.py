# shared base model for the temporary extracted raw file/text (after step 1: text extraction)

# paragraph = block of multiple sentences
# sentences = block of multiple lines
# (lines = smallest unit, single line, handled in frontend)

from typing import Literal

from pydantic import BaseModel, Field

from ..schemas import AssetData


class RawParagraph(BaseModel):
    """
    Paragraphs can contain multiple sentences and include images.
    They are separated by empty lines in the original source.
    Images are stored in the final sentences[] array in reading order.
    """

    type: Literal["text", "image"]
    text: str | None = None
    asset_id: str | None = None
    caption: str | None = None


class RawSection(BaseModel):
    """
    The sections/chapters that divide the text source.
    Each section can contain multiple paragraphs, that consist of multiple sentences.
    """

    title: str
    level: int = 1
    sentences: list[RawParagraph] = Field(default_factory=list)


class RawSource(BaseModel):
    """
    The intermediate output returned by every type specific
    extractor to get passed into the text cleaning stage.
    """

    title: str
    author: str = ""
    cover_asset_id: str | None = None
    sections: list[RawSection] = Field(default_factory=list)
    assets: dict[str, AssetData] = Field(default_factory=dict)