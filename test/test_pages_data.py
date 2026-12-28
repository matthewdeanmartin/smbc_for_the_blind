import json
from pathlib import Path
from zipfile import Path as ZipPath
from zipfile import ZipFile

from blind_smbc.data import load_best, ranked_runs
from blind_smbc.generator import read_data
from blind_smbc.package_data import package_data

from .test_blind_smbc_generator import transcript


def test_pages_archive_matches_ranking() -> None:
    expected = {"smbc_ground_truth.csv"}
    expected.update(f"runs/{run}/transcripts.jsonl" for run in ranked_runs())
    with ZipFile("blind_smbc/site-data.zip") as archive:
        assert set(archive.namelist()) == expected
        assert all(entry.file_size for entry in archive.infolist())
        rows, best = read_data(ZipPath(archive))
        assert rows
        assert {row.slug for row in rows} == best.keys()


def test_package_includes_only_site_inputs(tmp_path: Path) -> None:
    data = tmp_path / "out"
    data.mkdir()
    (data / "smbc_ground_truth.csv").write_text("slug\na\n", encoding="utf-8")
    (data / "comic.png").write_bytes(b"image")
    ranking = tmp_path / "best.json"
    ranking.write_text('{"runs":[{"run":"base"}]}', encoding="utf-8")
    item = {
        "slug": "a",
        "model": "model",
        "effort": "high",
        "prompt_version": "1",
        "created_at": "2026-12-28T00:00:00Z",
        "has_votey": True,
        "transcript": transcript("Duck").model_dump(),
        "response_id": "private",
        "completion_tokens": 42,
    }
    for run in ("base", "other"):
        path = data / "runs" / run / "transcripts.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(item) + "\n", encoding="utf-8")
    destination = tmp_path / "site-data.zip"
    package_data(data, ranking, destination)

    with ZipFile(destination) as archive:
        assert set(archive.namelist()) == {
            "smbc_ground_truth.csv",
            "runs/base/transcripts.jsonl",
        }
        stored = json.loads(archive.read("runs/base/transcripts.jsonl"))
        assert "response_id" not in stored and "completion_tokens" not in stored
        restored = load_best(ZipPath(archive), ranking)["a"].record
        assert restored.transcript == transcript("Duck")
