"""HTTP layer. Parses requests, calls services, maps errors to status codes."""

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.services import text_service
from app.services.text_service import InputTooLargeError

router = APIRouter()


def _error(status: int, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"message": message})


# Plain `def` (not `async def`): FastAPI runs it in a thread pool, so CPU-bound
# work in Rust does not block the event loop. The Rust side also releases the GIL.
@router.post("/analyze")
def analyze(file: Annotated[UploadFile, File()]) -> dict[str, int]:
    data = file.file.read()
    try:
        return asdict(text_service.analyze(data))
    except InputTooLargeError as e:
        raise _error(413, str(e)) from e
    except ValueError as e:
        raise _error(400, str(e)) from e


@router.post("/rot13")
def rot13(file: Annotated[UploadFile, File()]) -> Response:
    data = file.file.read()
    try:
        out = text_service.rot13(data)
    except InputTooLargeError as e:
        raise _error(413, str(e)) from e
    return Response(content=out, media_type="application/octet-stream")
