"""Exercise packaged command-line generators with reproducible inputs."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.networkFrames_test import round_trip


class GeneratorTests(TestCase):
    def test_generators(self):
        cases = [
            ("networkGenerator", "simple 5 6 4", "simpleNetwork", 6),
            ("networkGenerator", "binary 4 --rule 6789", "BinaryState", 5),
            ("BarabasiAlbertGenerator", "4 2 4", "BarabasiAlbert", 5),
            (
                "BarabasiAlbertGenerator",
                "4 2 4 --state-select",
                "BAPlusState",
                5,
            ),
            ("DegreeStateGenerator", "5 3 4", "DegreeState", 5),
            ("ErdosRenyiGenerator", "4 6", "ErdosRenyi", 7),
            ("StateBasedNetworkGenerator", "4", "StateBasedNetwork", 5),
            ("ForestFireModelGenerator", "0.4 0.3 0 8", "ForestFire", 8),
            (
                "ForestFireModelGenerator",
                "0.4 0.3 0 8 --undirected",
                "ForestFire",
                8,
            ),
        ]
        for module, args, name, count in cases:
            with (
                self.subTest(args=args, module=module),
                TemporaryDirectory() as tmp,
            ):
                subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "PyGNA.tests." + module,
                        "--seed",
                        "7",
                        *args.split(),
                    ],
                    cwd=tmp,
                    check=True,
                    timeout=60,
                )
                path = Path(tmp) / (name + ".graphML")
                frames = NetworkFrames()
                frames.readGraphML(path)
                self.assertEqual(len(frames.inputFrames), count)
                self.assertEqual(
                    frames.inputFrames[-1].is_directed(),
                    name == "ForestFire" and "--undirected" not in args,
                )
                self.assertTrue(round_trip(path))

    def test_tutorial(self):
        with TemporaryDirectory() as tmp:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "PyGNA.tutorial.PyGNA_Tutorial",
                    "--steps",
                    "2",
                    "--output",
                    tmp,
                ],
                cwd=tmp,
                check=True,
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertNotIn("WARNING", result.stdout)
            self.assertNotIn("Warning", result.stderr)
            for name in (
                "summary.json",
                "simulated.graphml",
                "changes.graphml",
                "BarabasiAlbert.graphML",
            ):
                self.assertGreater((Path(tmp) / name).stat().st_size, 0)
            self.assertTrue(list(Path(tmp).glob("*.pdf")))
