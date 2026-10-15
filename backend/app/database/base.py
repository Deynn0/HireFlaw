"""SQLAlchemy declarative base and shared ORM mixins."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# ---------------------------------------------------------------------------
# Declarative base
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    """Project-wide SQLAlchemy declarative base.

    Provides a shared ``type_annotation_map`` so that Python-native types
    used in ``Mapped[…]`` annotations resolve to the right SQL column types
    across both PostgreSQL and SQLite (via the dialect fallbacks registered
    in ``database.py``).
    """

    type_annotation_map: dict[Any, Any] = {
        str: String,
        datetime: DateTime(timezone=True),
        uuid.UUID: UUID(as_uuid=True),
    }

    def __repr__(self) -> str:  # pragma: no cover
        pk_cols = self.__mapper__.primary_key
        pk_vals = ", ".join(
            f"{col.name}={getattr(self, col.name)!r}" for col in pk_cols
        )
        return f"<{self.__class__.__name__} {pk_vals}>"


# ---------------------------------------------------------------------------
# Reusable mixins
# ---------------------------------------------------------------------------

class UUIDPrimaryKeyMixin:
    """Adds a UUID primary key column named ``id``.

    Usage::

        class MyModel(UUIDPrimaryKeyMixin, Base):
            __tablename__ = "my_models"
            ...
    """

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class TimestampMixin:
    """Adds ``created_at`` and ``updated_at`` audit columns.

    Both columns are timezone-aware and default to the current UTC timestamp
    at the database level via ``func.now()``.  ``updated_at`` is also
    refreshed automatically on every UPDATE.

    Usage::

        class MyModel(TimestampMixin, Base):
            __tablename__ = "my_models"
            ...
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
