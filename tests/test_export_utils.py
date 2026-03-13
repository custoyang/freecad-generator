from pathlib import Path
import tempfile
import unittest

from generator.export_utils import artifact_paths, build_metadata_manifest, ensure_dataset_layout, write_metadata_manifest


class ExportUtilsTests(unittest.TestCase):
    def test_layout_and_manifest_are_created(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "dataset"
            layout = ensure_dataset_layout(output_dir)

            self.assertTrue(layout["step"].exists())
            self.assertTrue(layout["stl"].exists())
            self.assertTrue(layout["thumbnails"].exists())

            manifest = build_metadata_manifest(
                dataset_name="demo",
                seed=99,
                entries=[
                    {
                        "id": "part_0000",
                        "family": "mechanical_bracket",
                        "volume": 10.0,
                    },
                    {
                        "id": "part_0001",
                        "family": "mechanical_bracket",
                        "volume": 30.0,
                    },
                ],
            )

            path = write_metadata_manifest(output_dir, manifest)
            self.assertTrue(path.exists())
            self.assertEqual(manifest["summary"]["volume_mean"], 20.0)

    def test_artifact_paths_match_expected_layout(self) -> None:
        paths = artifact_paths(Path("dataset"), "part_0123")
        self.assertEqual(paths["step"], "dataset/step/part_0123.step")
        self.assertEqual(paths["stl"], "dataset/stl/part_0123.stl")
        self.assertEqual(paths["thumbnail"], "dataset/thumbnails/part_0123.png")


if __name__ == "__main__":
    unittest.main()
