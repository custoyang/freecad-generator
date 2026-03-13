# FreeCAD Mechanical Parts Dataset Generator

This repository generates a reproducible CAD dataset for machine-learning experiments using FreeCAD's Python API. The default dataset family is a parametric two-hole mechanical bracket exported as both `STEP` and `STL`, with structured metadata for downstream tasks such as feature recognition, parameter prediction, and geometry reasoning.

## What it produces

For each sampled part, the generator can export:

- a watertight CAD model in `STEP`
- a triangulated mesh in `STL`
- metadata including the sampled parameters and measured volume

The dataset layout looks like this:

```text
freecad-generator/
├── generator/
│   ├── export_utils.py
│   ├── generate_parts.py
│   └── param_space.py
├── dataset/
│   ├── step/
│   ├── stl/
│   └── thumbnails/
├── examples/
│   └── preview_models.ipynb
└── tests/
```

## Parameters

Each bracket is sampled from a constrained parameter space:

- `width`
- `height`
- `thickness`
- `hole_diameter`
- `hole_spacing`
- `fillet_radius`

The sampler enforces geometry-safe constraints so the holes stay inside the plate and the outer fillet remains valid.

## Quick start

### 1. Install Python helpers

`FreeCAD` itself is not installed from `requirements.txt`; install it separately through your OS package manager or the official app bundle.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate sample metadata without FreeCAD

This is useful for checking the pipeline on any machine:

```bash
python3 -m generator.generate_parts --dry-run --count 10 --seed 7
```

The command writes `dataset/metadata.json` with sampled parameters and planned artifact paths.

### 3. Generate CAD files with FreeCAD

Run the script with `FreeCADCmd` (or `freecadcmd`, depending on your install):

```bash
FreeCADCmd generator/generate_parts.py --count 1000 --seed 42 --output-dir dataset
```

If your FreeCAD installation exposes its Python modules to a normal Python interpreter, this also works:

```bash
python3 -m generator.generate_parts --count 1000 --seed 42 --output-dir dataset
```

## Example metadata entry

```json
{
  "id": "part_0007",
  "family": "mechanical_bracket",
  "width": 87.441,
  "height": 38.564,
  "thickness": 6.732,
  "hole_diameter": 9.168,
  "hole_spacing": 48.119,
  "fillet_radius": 2.103,
  "volume": 19728.402958,
  "artifacts": {
    "step": "dataset/step/part_0007.step",
    "stl": "dataset/stl/part_0007.stl",
    "thumbnail": "dataset/thumbnails/part_0007.png"
  }
}
```

## ML use cases

- predict CAD parameters from mesh geometry
- classify part families or manufacturing features
- learn CAD-aware embeddings from aligned `STEP` and `STL` data
- estimate cost or printability from parametric metadata

## Project notes

- `generator/param_space.py` contains deterministic parameter sampling and validation.
- `generator/export_utils.py` creates the dataset layout and writes the metadata manifest.
- `generator/generate_parts.py` is the main CLI and FreeCAD export pipeline.
- `examples/preview_models.ipynb` provides a simple metadata exploration notebook.
- `tests/` covers the non-FreeCAD parts of the pipeline.

## Validation

Run the local tests with:

```bash
python3 -m unittest discover -s tests
```

## Next extensions

- add more part families such as enclosures or gears
- integrate Blender thumbnail rendering into `dataset/thumbnails`
- publish the manifest to Hugging Face Datasets
