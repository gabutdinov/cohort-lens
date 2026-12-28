import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import lens
from test_lens import report, sample


class Render(unittest.TestCase):
    def test_projection(self):
        from presentation import render

        s = render(
            report(
                sample(framework="PRIVATE_FRAMEWORK"),
                sample("B", host_processor_model_name="</script><img src=x>"),
            )
        )
        for forbidden in (
            "SECRET",
            "PRIVATE_FRAMEWORK",
            "</script><img src=x>",
            "<script src=",
        ):
            self.assertNotIn(forbidden, s)
        self.assertIn("connect-src 'none'", s)

    def test_empty(self):
        from presentation import render

        with self.assertRaises(ValueError):
            render(report(sample(Scenario="Offline")))

    def test_cli_offline_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run(
                [sys.executable, lens.__file__],
                cwd=d,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p.returncode, 2)
            self.assertIn("--fetch", p.stderr)
            self.assertFalse((Path(d) / "review").exists())

    @unittest.skipUnless(
        os.environ.get("LENS_CACHE"), "requires the pinned public metadata cache"
    )
    def test_snapshot_and_entrypoint(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "result"
            cmd = [
                sys.executable,
                lens.__file__,
                "--cache",
                str(Path(os.environ["LENS_CACHE"]).resolve()),
                "--out",
                str(out),
            ]
            subprocess.run(cmd, cwd=d, check=True, capture_output=True)
            self.assertEqual(
                subprocess.run(cmd, cwd=d, check=False, capture_output=True).returncode,
                2,
            )
            data = json.loads((out / "cohorts.json").read_text(encoding="utf8"))
            self.assertEqual(
                data["coverage"],
                {
                    "label": 47,
                    "shape": 41,
                    "host": 18,
                    "stack": 12,
                    "joint": 4,
                    "extra": 4,
                },
            )
            self.assertEqual(data["states"]["split"], 3)
            self.assertEqual(data["pairs"], 2)
            self.assertEqual(
                (out / "index.html").read_text(encoding="utf8"),
                __import__("presentation").render(data),
            )

    @unittest.skipUnless(
        os.environ.get("LENS_VERIFY"), "requires the verification cache"
    )
    def test_sql_detects_summary_tampering(self):
        from verify import verify

        root = Path(os.environ["LENS_VERIFY"])
        payload = lens.load(root)
        payload["coverage"]["joint"] += 1
        with self.assertRaisesRegex(ValueError, "coverage"):
            verify(root, payload, False)
