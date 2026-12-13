from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from cassava.api.detection import router as detection_router
from cassava.error_handlers import internal_error_handler
from cassava.presentation.pages import router as presentation_router
from model import get_yolov5

STATIC_DIR = Path(__file__).parent / "presentation" / "static"

app = FastAPI(
    title="CASSAVA API",
    description="Upload cassava image and the API will respond with cassava classes",
    version="0.0.1",
)
app.add_exception_handler(Exception, internal_error_handler)

app.state.model_cassava = get_yolov5(0.5)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(detection_router)
app.include_router(presentation_router)
