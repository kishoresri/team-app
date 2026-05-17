# main.py — FastAPI application with full CRUD endpoints for TeamMember.

import os

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import engine, get_db
from models import Base, TeamMember
from schemas import TeamMemberCreate, TeamMemberUpdate, TeamMemberResponse, PaginatedTeamResponse

# Create all tables on startup if they don't already exist.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Team Members API")

# ALLOWED_ORIGINS="https://example.com,https://www.example.com" in production.
# Falls back to wildcard when the variable is absent (local dev).
_raw_origins = os.environ.get("ALLOWED_ORIGINS", "")
allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()] or ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def root():
    return FileResponse("static/index.html")


# ── GET all members (paginated) ────────────────────────────────────────────────

@app.get("/team", response_model=PaginatedTeamResponse)
def get_all_members(
    db: Session = Depends(get_db),
    # Query() lets FastAPI validate the parameter and show it in the Swagger docs.
    limit: int = Query(default=10, ge=1, le=100, description="Number of results to return (max 100)"),
    offset: int = Query(default=0, ge=0, description="Number of results to skip"),
):
    """Return a page of team members plus the total count across all pages."""
    query = db.query(TeamMember)
    total_count = query.count()                        # hits the DB once for the total
    members = query.offset(offset).limit(limit).all() # hits the DB once for the page
    return PaginatedTeamResponse(total_count=total_count, limit=limit, offset=offset, members=members)


# ── GET search members by name or department ──────────────────────────────────

@app.get("/members/search", response_model=PaginatedTeamResponse)
def search_members(
    q: str = Query(description="Search term matched against name or department"),
    db: Session = Depends(get_db),
    limit: int = Query(default=10, ge=1, le=100, description="Number of results to return (max 100)"),
    offset: int = Query(default=0, ge=0, description="Number of results to skip"),
):
    """Search team members whose name or department contains the query string (case-insensitive)."""
    pattern = f"%{q}%"
    query = db.query(TeamMember).filter(
        or_(
            TeamMember.name.ilike(pattern),
            TeamMember.department.ilike(pattern),
        )
    )
    total_count = query.count()
    members = query.offset(offset).limit(limit).all()
    return PaginatedTeamResponse(total_count=total_count, limit=limit, offset=offset, members=members)


# ── GET one member by id ───────────────────────────────────────────────────────

@app.get("/team/{member_id}", response_model=TeamMemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):
    """Return a single team member, or 404 if the id doesn't exist."""
    member = db.query(TeamMember).filter(TeamMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="Team member not found")
    return member


# ── POST create a new member ───────────────────────────────────────────────────

@app.post("/team", response_model=TeamMemberResponse, status_code=201)
def create_member(payload: TeamMemberCreate, db: Session = Depends(get_db)):
    """Create a new team member from the request body and return the saved record."""
    # Check for duplicate email before inserting.
    if db.query(TeamMember).filter(TeamMember.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    member = TeamMember(**payload.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)  # Reloads the row so auto-set fields (id, created_at) are populated.
    return member


# ── PUT update an existing member ─────────────────────────────────────────────

@app.put("/team/{member_id}", response_model=TeamMemberResponse)
def update_member(member_id: int, payload: TeamMemberUpdate, db: Session = Depends(get_db)):
    """Update any subset of fields on an existing team member."""
    member = db.query(TeamMember).filter(TeamMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="Team member not found")

    # Only update fields that were explicitly provided in the request body.
    updates = payload.model_dump(exclude_unset=True)

    if "email" in updates:
        conflict = (
            db.query(TeamMember)
            .filter(TeamMember.email == updates["email"], TeamMember.id != member_id)
            .first()
        )
        if conflict:
            raise HTTPException(status_code=409, detail="Email already in use")

    for field, value in updates.items():
        setattr(member, field, value)

    db.commit()
    db.refresh(member)
    return member


# ── DELETE remove a member ─────────────────────────────────────────────────────

@app.delete("/team/{member_id}", status_code=204)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    """Permanently delete a team member. Returns 204 No Content on success."""
    member = db.query(TeamMember).filter(TeamMember.id == member_id).first()
    if member is None:
        raise HTTPException(status_code=404, detail="Team member not found")

    db.delete(member)
    db.commit()
