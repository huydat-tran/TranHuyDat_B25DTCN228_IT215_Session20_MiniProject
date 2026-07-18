from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.exceptions import HTTPException

from database import engine, Base
from responses import build_response
from routers import students

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student Management API - Structured")


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    return build_response(
        status_code=exc.status_code,
        message=exc.detail,
        request=request,
        error=exc.detail,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_details = [{"field": e["loc"][-1], "message": e["msg"]} for e in errors]
    return build_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu không hợp lệ",
        request=request,
        error=error_details,
    )


app.include_router(students.router)
