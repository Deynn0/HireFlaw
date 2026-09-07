"""Webhook service — verify HMAC signatures and dispatch events."""
import hashlib, hmac
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.settings import settings

class WebhookService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def process_incoming(self, body: bytes, headers: dict) -> None:
        sig = headers.get("x-signature", "")
        expected = hmac.new(settings.WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            raise ValueError("Invalid webhook signature")