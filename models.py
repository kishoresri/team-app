# models.py — SQLAlchemy ORM model that maps the TeamMember class to a database table.

from datetime import datetime, timezone
from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class TeamMember(Base):
    """Represents a single row in the team_members table."""

    __tablename__ = "team_members"

    # Auto-incrementing primary key — SQLAlchemy handles this automatically.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # index=True speeds up lookups by name (e.g. search/filter later).
    name: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    department: Mapped[str] = mapped_column(String(100))

    # Stored in UTC; default is set at the Python layer so it works across DB engines.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
