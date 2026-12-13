from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse

from cassava.config import MAX_IMAGE_UPLOAD_BYTES
from cassava.services.detection import InvalidImageError, run_detection

router = APIRouter()


@router.post("/detectImage")
async def detect_image(request: Request, file: UploadFile = File(...)):
    if file.size is not None and file.size > MAX_IMAGE_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds the maximum upload size")

    contents = bytearray()
    while chunk := await file.read(64 * 1024):
        if len(contents) + len(chunk) > MAX_IMAGE_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Image exceeds the maximum upload size")
        contents.extend(chunk)

    try:
        result = run_detection(bytes(contents), request.app.state.model_cassava)
    except InvalidImageError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return JSONResponse(content=result)
