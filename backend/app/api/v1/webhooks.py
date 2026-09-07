"""Webhooks management endpoints."""

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.webhooks import WebhookEventPayload
from app.services.webhook_service import WebhookService

router = APIRouter()


@router.post("/receive", status_code=status.HTTP_200_OK)
async def receive_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Receive and verify incoming webhook callbacks (HMAC-signed)."""
    body = await request.body()
    service = WebhookService(db)
    await service.process_incoming(body, headers=dict(request.headers))
    return Response(status_code=200)
