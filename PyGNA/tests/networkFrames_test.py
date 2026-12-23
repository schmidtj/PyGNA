"""Verify snapshot recovery, including node and edge attributes."""

import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.BarabasiAlbertGenerator import generateBarabasiAlbert


def compareNetworkFrames(firstFrames, secondFrames):
    return len(firstFrames) == len(secondFrames) and all(
        a.is_directed() == b.is_directed()
        and dict(a.nodes) == dict(b.nodes)
        and dict(a.adj) == dict(b.adj)
        for a, b in zip(firstFrames, secondFrames)
    )


def round_trip(path):
    frames = NetworkFrames()
    frames.readGraphML(path)
    frames.compressNetworkFrames()
    frames.decrompressNetworkFrames()
    return compareNetworkFrames(frames.inputFrames, frames.decompressedFrames)


class FrameTests(unittest.TestCase):
    def test_frames(self):
        with TemporaryDirectory() as tmp, chdir(tmp):
            generateBarabasiAlbert(4, 2, 4)
            self.assertTrue(round_trip(Path("BarabasiAlbert.graphML")))


if __name__ == "__main__":
    unittest.main()
