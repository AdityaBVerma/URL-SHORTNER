from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import string

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, HttpUrl

DATA_FILE = Path(__file__).parent / "urls.json"
ALPHABET = string.ascii_letters + string.digits
RESERVED_CODES = {"urls", "shorten", "docs", "redoc", "openapi.json"}

app = FastAPI(title="Simple URL Shortener")


class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_code: str | None = Field(default=None, min_length=3, max_length=20, pattern=r"^[a-zA-Z0-9_-]+$")


class URLRecord(BaseModel):
    short_code: str
    original_url: str
    created_at: str
    clicks: int = 0


def load_urls() -> dict[str, dict]:
    if not DATA_FILE.exists():
        return {}
    content = DATA_FILE.read_text(encoding="utf-8").strip()
    return json.loads(content) if content else {}


def save_urls(data: dict[str, dict]) -> None:
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def generate_code(existing: dict[str, dict], length: int = 6) -> str:
    for _ in range(10):
        code = "".join(secrets.choice(ALPHABET) for _ in range(length))
        if code not in existing:
            return code
    raise HTTPException(status_code=500, detail="Could not generate a unique short code")


@app.post("/shorten", response_model=URLRecord)
def shorten_url(payload: ShortenRequest) -> URLRecord:
    urls = load_urls()
    code = payload.custom_code or generate_code(urls)
    if code in RESERVED_CODES:
        raise HTTPException(status_code=400, detail="That short code is reserved")
    if code in urls:
        raise HTTPException(status_code=409, detail="Short code already exists")

    record = URLRecord(
        short_code=code,
        original_url=str(payload.url),
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        clicks=0,
    )
    urls[code] = record.model_dump()
    save_urls(urls)
    return record


@app.get("/urls", response_model=list[URLRecord])
def list_urls() -> list[URLRecord]:
    urls = load_urls()
    return [URLRecord(**item) for item in urls.values()]


@app.get("/{short_code}")
def redirect_to_url(short_code: str) -> RedirectResponse:
    urls = load_urls()
    if short_code not in urls:
        raise HTTPException(status_code=404, detail="Short URL not found")

    urls[short_code]["clicks"] += 1
    save_urls(urls)
    return RedirectResponse(url=urls[short_code]["original_url"], status_code=307)
