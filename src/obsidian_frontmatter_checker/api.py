from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .core import FrontmatterError, update_note_file


class UpdateRequest(BaseModel):
    path: Path = Field(..., description="Path to the Obsidian markdown file to update")
    names: list[str] = Field(..., min_length=1, description="Frontmatter item names to check off")


app = FastAPI(title="Obsidian Frontmatter Checker", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/update")
def update(request: UpdateRequest) -> dict[str, list[str]]:
    try:
        return update_note_file(request.path, request.names)
    except FrontmatterError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
