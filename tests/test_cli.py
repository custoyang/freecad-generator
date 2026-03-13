from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


class CliTests(unittest.TestCase):
    def test_dry_run_writes_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "dataset"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "generator.generate_parts",
                    "--dry-run",
                    "--count",
                    "3",
                    "--seed",
                    "11",
                    "--output-dir",
                    str(output_dir),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)

            manifest = json.loads((output_dir / "metadata.json").read_text())
            self.assertEqual(manifest["count"], 3)
            self.assertIsNone(manifest["parts"][0]["volume"])


if __name__ == "__main__":
    unittest.main()
