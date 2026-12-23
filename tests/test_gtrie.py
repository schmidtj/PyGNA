from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import networkx as nx
from GTrie.GTrie import GTrie

from PyGNA.gna import gna
from PyGNA.MotifExtraction import MotifExtraction
from PyGNA.NetworkFrames import NetworkFrames


class IntegrationTests(TestCase):
    def test_rule_selection(self):
        gna(motif=True)
        engine = MotifExtraction()
        before = nx.Graph()
        before.add_edge(0, 1, weight=2)
        after = before.copy()
        after[0][1]["weight"] = 3
        frames = NetworkFrames()
        frames.addGraph(before)
        frames.addGraph(after)
        frames.compressNetworkFrames()
        delta = frames._getCompressedNetworkAt(1)
        pattern = engine.prev_extraction.getExtractionSubgraphFromDelta(delta)
        self.assertEqual(pattern[0][1]["weight"], 2)
        engine.extractionMap = [[pattern, [delta], [0]]]
        engine.setSampleNum(10)
        engine.generateExtractionTree()
        host = nx.Graph()
        host.add_edge(5, 6, weight=2)
        host.add_edge(6, 7, weight=3)
        engine.generateGTrieExtractionPool(host)
        (match,) = engine.gtrieExtractionPool[0]
        self.assertEqual(set(match), {5, 6})
        engine.clearUsedRewritingRules()
        rule = engine.selectRewritingRuleGTrie((match, 0, 0))
        frames._decompress(host, rule)
        self.assertEqual(host[5][6]["weight"], 3)

    def test_motif_sampling(self):
        engine = MotifExtraction()
        before = nx.path_graph(3)
        after = nx.empty_graph(3)
        engine.network.addGraph(before)
        engine.network.addGraph(after)
        engine.network.compressNetworkFrames()
        with (
            patch.object(engine.display, "pieChart"),
            patch("GTrie.GTrie.random.random", return_value=0),
        ):
            engine.sampleNetworkAt(1, 1)
        pattern = engine.extractionMap[0][0]
        self.assertTrue(nx.is_isomorphic(before, pattern))

    def test_graphml(self):
        frames = NetworkFrames()
        frames.addGraph(nx.path_graph(3))
        frames.addGraph(nx.complete_graph(3))
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "frames.graphml")
            frames.writeGraphs(path)
            restored = NetworkFrames()
            restored.readGraphML(path)
            trie = GTrie(False)
            trie.insert_from_network_frames(path)
            for i, graph in enumerate(restored.getInputNetworks()):
                trie.GTrieMatch(graph, labels=True)
                self.assertEqual(list(trie.getMatches(True)), [i])
            self.assertEqual(len(restored.getInputNetworks()), 2)

    def test_iterative_simulation(self):
        model = gna(motif=True)
        frames = model.networkFrames
        frames.addGraph(nx.path_graph(3))
        frames.addGraph(nx.empty_graph(3))
        frames.compressNetworkFrames()
        engine = model.motifExtraction
        engine.setNetworkFrames(frames)
        simulation = model.simulation
        with (
            patch.object(engine.display, "pieChart"),
            patch.object(engine, "displayUsedRewritingRuleGraph"),
            patch.object(simulation, "displayComparisonData"),
            patch("GTrie.GTrie.random.random", return_value=0),
        ):
            simulation.runIterativeMotifSimulation(3, 1)
        final = simulation.simulationNetworkList[0].getInputNetworkAt(1)
        self.assertEqual(len(final), 3)
        self.assertEqual(final.number_of_edges(), 0)

    def test_bundled_frames(self):
        fixtures = Path(__file__).resolve().parents[1] / "PyGNA" / "tests"
        for name in ("digraph", "undirected", "randBinaryState"):
            frames = NetworkFrames()
            frames.readGraphML(str(fixtures / (name + ".graphML")))
            frames.inputFrames = frames.inputFrames[:5]
            self.assertEqual(len(frames.inputFrames), 5)
            frames.compressNetworkFrames()
            frames.decrompressNetworkFrames()
            self.assertEqual(len(frames.decompressedFrames), 5)
            for a, b in zip(frames.inputFrames, frames.decompressedFrames):
                self.assertEqual(dict(a.nodes), dict(b.nodes))
                self.assertEqual(dict(a.adj), dict(b.adj))

    def test_no_eligible_motifs(self):
        engine = MotifExtraction()
        engine.network.addGraph(nx.empty_graph(3))
        engine.network.addGraph(nx.path_graph(3))
        engine.network.compressNetworkFrames()
        with patch("GTrie.GTrie.random.random", return_value=0):
            with self.assertRaisesRegex(ValueError, "No eligible"):
                engine.sampleNetworkAt(2, 1, connected_only=True)

    def test_whole_network_sampling(self):
        engine = MotifExtraction()
        engine.network.addGraph(nx.path_graph(3))
        engine.network.addGraph(nx.empty_graph(3))
        engine.network.compressNetworkFrames()
        with (
            patch.object(engine.display, "pieChart"),
            patch("GTrie.GTrie.random.random", return_value=0),
        ):
            engine.sampleNetwork(3, 2)
        self.assertEqual(len(engine.extractionMap), 1)
        self.assertEqual(len(engine.extractionMap[0][1]), 2)
