import random
import string

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import URL
from app.schemas import URLCreate, URLShortenResponse, URLStatsResponse, URLListItem

router = APIRouter()


def generate_short_code(length: int = 6) -> str:
    """Generate a random alphanumeric short code."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


@router.post("/shorten", response_model=URLShortenResponse, status_code=201)
def shorten_url(payload: URLCreate, db: Session = Depends(get_db)):
    """
    Shorten a URL. If the original URL has already been shortened,
    return the existing short code instead of creating a duplicate.
    """
    original_url = str(payload.original_url)

    # Return existing entry if the original URL was already shortened
    existing = db.query(URL).filter(URL.original_url == original_url).first()
    if existing:
        return URLShortenResponse(
            short_url=f"{settings.base_url}/{existing.short_code}",
            short_code=existing.short_code,
        )

    # Generate a unique short code
    while True:
        short_code = generate_short_code()
        if not db.query(URL).filter(URL.short_code == short_code).first():
            break

    url_entry = URL(original_url=original_url, short_code=short_code)
    db.add(url_entry)
    db.commit()
    db.refresh(url_entry)

    return URLShortenResponse(
        short_url=f"{settings.base_url}/{url_entry.short_code}",
        short_code=url_entry.short_code,
    )


@router.get("/urls", response_model=list[URLListItem])
def list_urls(db: Session = Depends(get_db)):
    """Return all shortened URLs with their stats."""
    return db.query(URL).order_by(URL.created_at.desc()).all()


@router.get("/stats/{short_code}", response_model=URLStatsResponse)
def get_stats(short_code: str, db: Session = Depends(get_db)):
    """Return statistics for a specific short code."""
    url_entry = db.query(URL).filter(URL.short_code == short_code).first()
    if not url_entry:
        raise HTTPException(status_code=404, detail="Short code not found")
    return url_entry


@router.get("/{short_code}")
def redirect_to_url(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect to the original URL corresponding to the short code,
    and increment the click counter.
    """
    url_entry = db.query(URL).filter(URL.short_code == short_code).first()
    if not url_entry:
        raise HTTPException(status_code=404, detail="Short code not found")

    url_entry.clicks += 1
    db.commit()

    return RedirectResponse(url=url_entry.original_url, status_code=307)


@router.delete("/{short_code}", status_code=204)
def delete_url(short_code: str, db: Session = Depends(get_db)):
    """Delete a shortened URL entry."""
    url_entry = db.query(URL).filter(URL.short_code == short_code).first()
    if not url_entry:
        raise HTTPException(status_code=404, detail="Short code not found")

    db.delete(url_entry)
    db.commit()
    return Response(status_code=204)
