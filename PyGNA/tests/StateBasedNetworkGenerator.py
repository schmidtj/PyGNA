import random

import networkx as nx

from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.networkGenerator import addEdge, addNodeSimple, cli


def generateStateBasedNetwork(timeSteps):
    """Let a state-one node choose a peer before each new arrival."""
    graph = nx.Graph()
    frames = NetworkFrames()
    for u in range(3):
        addNodeSimple(graph, u)
    addEdge(graph)
    addEdge(graph)
    frames.addGraph(graph)
    for _ in range(timeSteps):
        choices = [u for u in graph if graph.nodes[u]["state"]]
        if choices:
            u = random.choice(choices)
            graph.add_edge(u, random.choice([v for v in graph if v != u]))
        addNodeSimple(graph, len(graph))
        frames.addGraph(graph)
    frames.writeGraphs("StateBasedNetwork.graphML")
    return frames


if __name__ == "__main__":
    cli(generateStateBasedNetwork, [("steps", int)])
