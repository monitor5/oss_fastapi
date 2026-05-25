from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

from courses import course_router

app = FastAPI(title="Course Records API")


@app.get("/")
async def welcome() -> dict[str, str]:
    return {"msg": "Course Records API is running"}


app.include_router(course_router)


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Unexpected server error. The server is still running.",
            "path": str(request.url.path),
        },
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
