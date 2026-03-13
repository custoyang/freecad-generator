from __future__ import annotations

import argparse
import sys
from pathlib import Path
import random

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from generator.export_utils import artifact_paths, build_metadata_manifest, ensure_dataset_layout, write_metadata_manifest
from generator.param_space import DEFAULT_PARAMETER_SPACE, sample_bracket_parameters


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a FreeCAD dataset of parametric mechanical brackets.")
    parser.add_argument("--count", type=int, default=100, help="Number of parts to generate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible sampling.")
    parser.add_argument("--output-dir", default="dataset", help="Directory where dataset artifacts are written.")
    parser.add_argument(
        "--dataset-name",
        default="freecad-mechanical-brackets",
        help="Name stored in the metadata manifest.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Sample parameters and write metadata without requiring FreeCAD or exporting CAD files.",
    )
    return parser.parse_args(argv)


def load_freecad_modules() -> tuple[object, object, object, object]:
    try:
        import FreeCAD  # type: ignore
        import Import  # type: ignore
        import Mesh  # type: ignore
        import Part  # type: ignore
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "FreeCAD Python modules are unavailable. Run this script with FreeCADCmd or a Python environment "
            "that exposes FreeCAD, or use --dry-run for metadata-only output."
        ) from exc

    return FreeCAD, Import, Mesh, Part


def build_bracket_shape(FreeCAD: object, Part: object, params: object) -> object:
    base = Part.makeBox(params.width, params.height, params.thickness)
    if params.fillet_radius > 0:
        base = base.makeFillet(params.fillet_radius, base.Edges)

    half_spacing = params.hole_spacing / 2.0
    hole_height = params.thickness + 0.2
    hole_radius = params.hole_diameter / 2.0

    left_hole = Part.makeCylinder(
        hole_radius,
        hole_height,
        FreeCAD.Vector((params.width / 2.0) - half_spacing, params.height / 2.0, -0.1),
    )
    right_hole = Part.makeCylinder(
        hole_radius,
        hole_height,
        FreeCAD.Vector((params.width / 2.0) + half_spacing, params.height / 2.0, -0.1),
    )

    return base.cut(left_hole).cut(right_hole)


def export_part(feature: object, step_path: str, stl_path: str, Import: object, Mesh: object) -> None:
    Import.export([feature], step_path)
    Mesh.export([feature], stl_path)


def generate_dataset(args: argparse.Namespace) -> Path:
    output_dir = Path(args.output_dir)
    ensure_dataset_layout(output_dir)

    rng = random.Random(args.seed)
    entries: list[dict] = []

    freecad_modules = None if args.dry_run else load_freecad_modules()

    for index in range(args.count):
        params = sample_bracket_parameters(index=index, rng=rng, space=DEFAULT_PARAMETER_SPACE)
        entry = params.to_metadata()
        entry["artifacts"] = artifact_paths(output_dir, params.part_id)

        if args.dry_run:
            entry["volume"] = None
            entries.append(entry)
            continue

        FreeCAD, Import, Mesh, Part = freecad_modules
        doc = FreeCAD.newDocument(params.part_id)
        try:
            feature = doc.addObject("Part::Feature", "Bracket")
            feature.Label = params.part_id
            feature.Shape = build_bracket_shape(FreeCAD, Part, params)
            doc.recompute()

            export_part(
                feature=feature,
                step_path=entry["artifacts"]["step"],
                stl_path=entry["artifacts"]["stl"],
                Import=Import,
                Mesh=Mesh,
            )

            entry["volume"] = round(feature.Shape.Volume, 6)
            entries.append(entry)
        finally:
            FreeCAD.closeDocument(doc.Name)

    manifest = build_metadata_manifest(args.dataset_name, args.seed, entries)
    return write_metadata_manifest(output_dir, manifest)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.count <= 0:
        print("--count must be greater than zero.", file=sys.stderr)
        return 2

    try:
        metadata_path = generate_dataset(args)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Wrote dataset manifest to {metadata_path}")
    return 0


def _is_freecad_script_entry() -> bool:
    return len(sys.argv) > 1 and Path(sys.argv[1]).name == Path(__file__).name


if __name__ == "__main__":
    raise SystemExit(main())

if _is_freecad_script_entry():
    raise SystemExit(main(sys.argv[2:]))
