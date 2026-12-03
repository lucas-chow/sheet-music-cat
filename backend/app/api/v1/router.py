"""The API router.

One router per domain, mounted under the version prefix in `main.py`
(DEV-API-01).
"""

from fastapi import APIRouter

from app.api.v1 import jobs, scores, tracks, uploads

api_router = APIRouter()
api_router.include_router(scores.router)
api_router.include_router(jobs.router)
api_router.include_router(uploads.router)
api_router.include_router(tracks.router)
