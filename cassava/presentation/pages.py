from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()
TEMPLATE_DIR = Path(__file__).parent / "templates"


@router.get("/")
def helloWorld():
    return {"Hello": "World"}


@router.get("/Home", response_class=HTMLResponse)
async def Home():
    return HTMLResponse((TEMPLATE_DIR / "home.html").read_text(encoding="utf-8"))


@router.get("/Healthy", response_class=HTMLResponse)
async def Healthy():
    return HTMLResponse((TEMPLATE_DIR / "healthy.html").read_text(encoding="utf-8"))


@router.get("/CBSD", response_class=HTMLResponse)
async def CBSD():
    return HTMLResponse((TEMPLATE_DIR / "cbsd.html").read_text(encoding="utf-8"))


@router.get("/CGM", response_class=HTMLResponse)
async def CGM():
    return HTMLResponse((TEMPLATE_DIR / "cgm.html").read_text(encoding="utf-8"))


@router.get("/CMD", response_class=HTMLResponse)
async def CMD():
    return HTMLResponse((TEMPLATE_DIR / "cmd.html").read_text(encoding="utf-8"))


@router.get("/CBB", response_class=HTMLResponse)
async def CBB():
    return HTMLResponse((TEMPLATE_DIR / "cbb.html").read_text(encoding="utf-8"))


@router.get("/About", response_class=HTMLResponse)
async def about():
    return HTMLResponse((TEMPLATE_DIR / "about.html").read_text(encoding="utf-8"))


@router.get("/Detect", response_class=HTMLResponse)
async def Detect():
    return HTMLResponse((TEMPLATE_DIR / "detect.html").read_text(encoding="utf-8"))
