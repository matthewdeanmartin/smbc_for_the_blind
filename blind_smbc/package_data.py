"""Package the comic index and ranked transcripts for a clean Pages checkout."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from blind_smbc.data import TranscriptRecord, ranked_runs, write_bytes_atomic


def package_data(data: Path, ranking: Path, destination: Path) -> None:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        # ZipInfo uses a fixed timestamp so rebuilding unchanged inputs is stable.
        index = data / "smbc_ground_truth.csv"
        archive.writestr(ZipInfo(index.name), index.read_bytes(), ZIP_DEFLATED)
        for run in ranked_runs(ranking):
            path = data / "runs" / run / "transcripts.jsonl"
            with path.open(encoding="utf-8") as source:
                lines = [
                    TranscriptRecord.model_validate_json(line).model_dump_json()
                    for line in source
                    if line.strip()
                ]
            if not lines:
                raise ValueError(f"No transcripts in {path}")
            name = path.relative_to(data).as_posix()
            archive.writestr(ZipInfo(name), "\n".join(lines) + "\n", ZIP_DEFLATED)
    write_bytes_atomic(destination, buffer.getvalue())


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Scraper output directory")
    package_data(
        parser.parse_args().data, here.parent / "best.json", here / "site-data.zip"
    )
