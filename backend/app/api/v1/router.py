"""API v1 main router."""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    batch,
    candidates,
    health,
    jobs,
    matching,
    parse,
    skills,
    stats,
    webhooks,
)

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(stats.router, prefix="/stats", tags=["Stats"])
api_router.include_router(parse.router, prefix="/parse", tags=["Parse"])
api_router.include_router(batch.router, prefix="/batch", tags=["Batch"])
api_router.include_router(candidates.router, prefix="/candidates", tags=["Candidates"])
api_router.include_router(matching.router, prefix="/matching", tags=["Matching"])
api_router.include_router(skills.router, prefix="/skills", tags=["Skills"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
