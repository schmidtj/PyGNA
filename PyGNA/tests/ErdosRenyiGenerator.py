import random
from itertools import combinations

import networkx as nx

from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.networkGenerator import addNodeSimple, cli


def generateErdosRenyi(numNodes, numEdges):
    """Add one uniformly sampled unused edge per step."""
    if numNodes < 0 or not 0 <= numEdges <= numNodes * (numNodes - 1) // 2:
        raise ValueError("Impossible number of nodes or edges")
    graph = nx.Graph()
    frames = NetworkFrames()
    for node in range(numNodes):
        addNodeSimple(graph, node)
    frames.addGraph(graph)
    for edge in random.sample(list(combinations(graph, 2)), numEdges):
        graph.add_edge(*edge)
        frames.addGraph(graph)
    frames.writeGraphs("ErdosRenyi.graphML")
    return frames


if __name__ == "__main__":
    cli(generateErdosRenyi, [("nodes", int), ("edges", int)])
