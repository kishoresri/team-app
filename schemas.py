# schemas.py — Pydantic models used for request validation and response serialization.
# Keeping these separate from the ORM model means the API contract is independent
# of the database schema, so changes to one don't silently break the other.

from datetime import datetime
from pydantic import BaseModel, EmailStr


class TeamMemberBase(BaseModel):
    """Fields shared by create and update payloads."""
    name: str
    role: str
    email: EmailStr      # Pydantic validates the email format automatically.
    department: str


class TeamMemberCreate(TeamMemberBase):
    """Schema for POST /team — inherits all fields from TeamMemberBase."""
    pass


class TeamMemberUpdate(BaseModel):
    """Schema for PUT /team/{id} — all fields are optional so partial updates work."""
    name: str | None = None
    role: str | None = None
    email: EmailStr | None = None
    department: str | None = None


class TeamMemberResponse(TeamMemberBase):
    """Schema returned by all endpoints — includes server-generated fields."""
    id: int
    created_at: datetime

    # model_config tells Pydantic to read data from ORM object attributes,
    # not just plain dicts.
    model_config = {"from_attributes": True}


class PaginatedTeamResponse(BaseModel):
    """Wraps a page of results with metadata so the caller knows where they are in the list."""
    total_count: int        # total rows in the table, ignoring pagination
    limit: int              # how many results were requested per page
    offset: int             # how many rows were skipped
    members: list[TeamMemberResponse]
