from fastapi import Request
from fastapi.responses import JSONResponse
from typing import Any
from datetime import datetime, timezone


def build_response(
    status_code: int,
    message: str,
    request: Request,
    data: Any = None,
    error: Any = None,
):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "path": request.url.path,
        },
    )
