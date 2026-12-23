"""Generate network snapshots, score attachment models and replay changes.

Run with python -m PyGNA.tutorial.PyGNA_Tutorial --output example
Authors: Jeffrey Schmidt, Benjamin Bush and Hiroki Sayama.
"""

import argparse
import json
import random
from contextlib import chdir
from pathlib import Path

from PyGNA.gna import gna
from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.BarabasiAlbertGenerator import generateBarabasiAlbert
from PyGNA.tests.networkFrames_test import compareNetworkFrames
from PyGNA.UserExtractions import UserExtractions


class AttachmentModels(UserExtractions):
    # PyGNA supplies the node properties inside each scoring function.
    # Adding one lets an isolated node receive its first connection.
    def nodeDegree():
        return degree + 1  # noqa: F821

    def closeness():
        return cCentrality + 1  # noqa: F821

    def uniform():
        return 1


def run(steps=3, seed=42):
    """Run in an empty output directory."""
    random.seed(seed)
    # 1. Each arrival connects to two old nodes. Its two new links
    # form a three-vertex path in the graph of changes.
    original = generateBarabasiAlbert(4, 2, steps)
    model = gna(motif=True)
    model.openGraphMLNetwork("BarabasiAlbert.graphML")
    frames = model.networkFrames
    frames.writeCompressedFrames("changes.graphml")
    recovered = NetworkFrames()
    recovered.readCompressedGraphML("changes.graphml")
    recovered.decrompressNetworkFrames()
    if not compareNetworkFrames(
        original.inputFrames, recovered.decompressedFrames
    ):
        raise RuntimeError("Frame compression lost data")

    # 2. Compare attachment hypotheses by cumulative log likelihood.
    # This lesson is independent of the motif-based simulation below.
    model.addUserExtractions(AttachmentModels)
    model.findExtractionMechanism()
    winner = model.extraction.winningModelName
    if model.extraction.winningModel is None:
        raise RuntimeError("No attachment model could be scored")

    # 3. G-Trie finds patterns in each change and locates applicable
    # rewriting rules in the simulated network. Endpoints can differ.
    model.runGNA(1, 3, motif=True, sampleSize=8)
    simulated = model.simulation.simulationNetworkList[0]
    simulated.writeGraphs("simulated.graphml")
    restored = NetworkFrames()
    restored.readGraphML("simulated.graphml")
    if not compareNetworkFrames(simulated.inputFrames, restored.inputFrames):
        raise RuntimeError("Simulation did not survive GraphML export")
    counts = [[len(g), g.number_of_edges()] for g in restored.inputFrames]
    expected = [[4 + i, 2 * i] for i in range(steps + 1)]
    if counts != expected:
        raise RuntimeError(f"Unexpected growth: {counts}")
    summary = dict(
        seed=seed, winning_model=winner, simulated_nodes_and_edges=counts
    )
    Path("summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("pygna-example"))
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("Use at least one step")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("Choose an empty output directory")
    with chdir(args.output):
        run(args.steps, args.seed)


if __name__ == "__main__":
    main()
