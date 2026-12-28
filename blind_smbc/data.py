"""Read the comic index and ranked JSONL transcripts from the site snapshot."""

import csv
import datetime as dt
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from zipfile import Path as ZipPath

from pydantic import BaseModel


class ComicRow(BaseModel):
    slug: str
    url: str
    date: dt.date | None = None
    page_title: str | None = None
    hover_text: str | None = None


class Line(BaseModel):
    kind: Literal["speech", "thought", "caption", "sign", "sound"]
    speaker: str
    text: str


class Panel(BaseModel):
    action: str
    lines: list[Line]


class Character(BaseModel):
    name: str
    look: str


class Transcript(BaseModel):
    characters: list[Character]
    panels: list[Panel]
    votey_panels: list[Panel]
    description: str
    explanation: str
    uncertain: list[str]


class TranscriptRecord(BaseModel):
    """Public fields only. Ignore provider metadata in the scraper's raw export."""

    slug: str
    model: str
    effort: str
    prompt_version: str
    created_at: dt.datetime
    has_votey: bool
    transcript: Transcript


@dataclass(frozen=True)
class Best:
    run: str
    record: TranscriptRecord


def ranked_runs(best_file: Path = Path("best.json")) -> list[str]:
    runs = [
        entry["run"]
        for entry in json.loads(best_file.read_text(encoding="utf-8"))["runs"]
    ]
    if not runs or len(runs) != len(set(runs)):
        raise ValueError(f"Expected a nonempty list of unique runs in {best_file}")
    return runs


def load_best(data: Path | ZipPath, ranking: Path) -> dict[str, Best]:
    """Later records and higher-ranked runs take precedence for the same slug."""
    best = {}
    for run in ranked_runs(ranking):
        path = data / "runs" / run / "transcripts.jsonl"
        with path.open("r", encoding="utf-8") as source:
            for line in source:
                if line.strip():
                    record = TranscriptRecord.model_validate_json(line)
                    best[record.slug] = Best(run, record)
    return best


def load_comics(path: Path | ZipPath) -> list[ComicRow]:
    with path.open("r", encoding="utf-8", newline="") as source:
        return [
            ComicRow.model_validate({k: v.strip() or None for k, v in row.items()})
            for row in csv.DictReader(source)
        ]


def sort_comics(rows: list[ComicRow]) -> list[ComicRow]:
    return sorted(rows, key=lambda row: (row.date or dt.date.min, row.slug, row.url))


def real_hover_text(row: ComicRow) -> str:
    hover = (row.hover_text or "").strip()
    return "" if hover in {row.page_title, str(row.date)} else hover


def write_bytes_atomic(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_bytes(content)
    os.replace(temp, path)
