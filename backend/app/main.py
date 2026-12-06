from fastapi import FastAPI, HTTPException, UploadFile

from app.schemas import Source, TextImport

app = FastAPI()


# syntax checks across backend with ruff check 

# backend status
@app.get("/")
async def read_main():
    return {"msg": "reachable"}

# post file to backend and receive source as json response, not implemented yet
@app.post(
    "/import/file",
    response_model=Source # the processed source, containing metadata, toc, sentences, assets
)
async def import_file(file: UploadFile) -> Source: # https://fastapi.tiangolo.com/tutorial/request-files/
    file = await file.read()

    # 415 for unsupported media type! add real type file checking

    if len(file) == 0:
        raise HTTPException(status_code=422, detail="File is empty.")
    if len(file) > 100_000_000: # 100MB max
        raise HTTPException(status_code=413, detail="File is too large.")

    # file received, but no processing pipeline yet
    raise HTTPException(status_code=501, detail="File received but no processing pipeline yet.")

    # return processed source


# post text to backend and receive source as json response, returns unprocessed text right now
@app.post("/import/text", response_model=TextImport) # raw text as JSON body https://fastapi.tiangolo.com/tutorial/body/
async def import_text(upload: TextImport) -> TextImport:
    return upload
