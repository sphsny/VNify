# extraction/url
# references:
# web page encoding: https://unicodefyi.com/guide/unicode-data-science/
# HTTP content type header, HTML meta tag, XML declaration, BOM
# handle encoding with requests and BeautifulSoup
# https://www.nltk.org/book/ch03.html

from .base import RawSource


# fetch a web page, extract text and assets, return RawSource
def extract_url(url: str) -> RawSource:
    raise NotImplementedError("URL import is not implemented yet.")
