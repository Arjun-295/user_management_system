from fastapi import FastAPI

from app.api.v1.router import api_router

app = FastAPI(
    title="User Management API",
    description="Production-oriented User Management System",
    version="1.0.0",
)

app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}