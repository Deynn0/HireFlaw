"""Pydantic schemas — Skill."""

import uuid
from typing import List, Optional

from pydantic import BaseModel


class SkillResponse(BaseModel):
    id: uuid.UUID
    name: str
    taxonomy_id: Optional[str] = None
    category: Optional[str] = None
    parent_id: Optional[uuid.UUID] = None
    aliases: Optional[List[str]] = None

    model_config = {"from_attributes": True}


class SkillListResponse(BaseModel):
    items: List[SkillResponse]
    total: int
    page: int
    page_size: int
