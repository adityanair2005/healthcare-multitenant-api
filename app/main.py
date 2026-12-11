
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.api.routes import (
    auth,
    patients,
    doctors,
    appointments,
    branches,
)


app = FastAPI(
    title="Healthcare Multi-Tenant API",
    description=(
        "Secure REST API for a multi-branch healthcare management "
        "system with branch-level data isolation."
    ),
    version="1.0.0",
)


# Standard HTTP error handler
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
            }
        },
        headers=exc.headers,
    )


# Standard validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": jsonable_encoder(exc.errors()),
            }
        },
    )


# Register API routes
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(branches.router)


@app.get("/", tags=["Health"])
def home():
    return {
        "message": "Healthcare Multi-Tenant API is running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
