"""
Main backend application entrypoint.
Mounts api router, health, and static docs.
"""
from backend.app.api.v1.router import app
from backend.app.core.config import settings

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=settings.debug)
