from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path


def ensure_dataset_layout(output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    paths = {
        "root": output_dir,
        "step": output_dir / "step",
        "stl": output_dir / "stl",
        "thumbnails": output_dir / "thumbnails",
    }

    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)

    return paths


def artifact_paths(output_dir: Path, part_id: str) -> dict[str, str]:
    return {
        "step": str(output_dir / "step" / f"{part_id}.step"),
        "stl": str(output_dir / "stl" / f"{part_id}.stl"),
        "thumbnail": str(output_dir / "thumbnails" / f"{part_id}.png"),
    }


def build_metadata_manifest(
    dataset_name: str,
    seed: int,
    entries: list[dict],
) -> dict:
    volumes = [entry["volume"] for entry in entries if entry.get("volume") is not None]

    return {
        "dataset_name": dataset_name,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(entries),
        "seed": seed,
        "summary": {
            "families": sorted({entry["family"] for entry in entries}),
            "volume_min": min(volumes) if volumes else None,
            "volume_max": max(volumes) if volumes else None,
            "volume_mean": round(sum(volumes) / len(volumes), 6) if volumes else None,
        },
        "parts": entries,
    }


def write_metadata_manifest(output_dir: Path, manifest: dict) -> Path:
    target = output_dir / "metadata.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return target
