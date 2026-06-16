from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()

@router.get("/{name}")
def get_report(name: str):
    return FileResponse(f"reports/{name}.pdf")