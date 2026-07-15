from fastapi import FastAPI

from ai_customer_support_system.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    Basic health endpoint.

    This proves:
    - FastAPI can import the app.
    - backend/.env configuration can load.
    - the API process can answer HTTP requests.
    """

    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.environment,
    }