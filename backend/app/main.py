from fastapi import FastAPI

from app.api.routes.text import router as text_router

app = FastAPI(title="FastAPI + PyO3 template")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(text_router)
