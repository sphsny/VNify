from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile

from app.extractors.epub import extract_epub
from app.extractors.pdf import extract_pdf
from app.extractors.text import extract_text, extract_txt
from app.extractors.url import extract_url
from app.pipeline import process_source
from app.schemas import Source, TextImport, URLImport

app = FastAPI()

# OpenAPI doc on :8000/docs, syntax checks across backend with ruff check

# -- endpoints --
# /
# /import/file
# /import/text
# /import/URL

# maybe later SQLite for user account endpoints

# backend status
@app.get("/")
async def read_main():
    return {"msg": "reachable"}


# post file to backend and receive source as json response
@app.post(
    "/import/file",
    response_model=Source # the processed source, containing metadata, toc, sentences, assets
)
async def import_file(file: UploadFile) -> Source: # https://fastapi.tiangolo.com/tutorial/request-files/
    data = await file.read()

    # 415 for unsupported media type, add real type file checking (in later sprints for web security specifically)

    if len(data) == 0:
        raise HTTPException(status_code=422, detail="File is empty.")
    if len(data) > 100_000_000: # 100MB max
        raise HTTPException(status_code=413, detail="File is too large.")

    filename = file.filename
    suffix = Path(filename).suffix.lower()

    if suffix not in (".txt", ".epub", ".pdf"):
        raise HTTPException(
            status_code=415,
            detail=f"{suffix or 'File type'} not supported, please upload a .txt, .epub or .pdf file.",
        )

    try: # format-specific file extractors
        if suffix == ".epub":
            extracted = extract_epub(data, filename)
        elif suffix == ".pdf":
            extracted = extract_pdf(data, filename)
        else:
            extracted = extract_txt(data, filename)

    # exceptions: https://docs.python.org/3/builtins/exceptions.html

    except UnicodeDecodeError:
        raise HTTPException(status_code=422, detail="File is not UTF-8 text.") # default, 99% use utf-8 encoding
    
    except NotImplementedError as error:
        raise HTTPException(status_code=501, detail=str(error))

    # return processed source (passes through pipeline.py)
    return process_source(extracted)


# post text to backend and receive source as json response
@app.post("/import/text", response_model=Source) # raw text as JSON body https://fastapi.tiangolo.com/tutorial/body/
async def import_text(upload: TextImport) -> Source:
    return process_source(extract_text(upload.text))


# post URL link to backend and receive source as json response
@app.post("/import/URL", response_model=Source)
async def import_url(upload: URLImport) -> Source:
    try:
        extracted = extract_url(str(upload.url)) # HttpUrl is an object, pass url as string into extractor

    except NotImplementedError as error:
        raise HTTPException(status_code=501, detail=str(error))

    return process_source(extracted)