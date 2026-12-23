import math
import random

import networkx as nx

from PyGNA.NetworkFrames import NetworkFrames
from PyGNA.tests.networkGenerator import cli


def generateForrestFireNetwork(
    forwardProbability, backwardRatio, orphan, iterations, digraph=True
):
    """Grow a graph by following a random ambassador's links."""
    p = forwardProbability
    if not (0 < p < 1 and 0 <= backwardRatio <= 1 and 0 <= orphan <= 1):
        raise ValueError(
            "Forward probability must be in (0,1) and other probabilities in [0,1]"
        )
    n = math.ceil(1 / (p * (1 - p)))
    graph = nx.DiGraph() if digraph else nx.Graph()
    frames = NetworkFrames()
    for v in range(iterations):
        graph.add_node(v)
        if v and random.random() >= orphan:
            burned = []
            burn(p, n, backwardRatio, graph, random.randrange(v), burned)
            graph.add_edges_from((v, u) for u in burned)
        frames.addGraph(graph)
    frames.writeGraphs("ForestFire.graphML")
    return frames


def burn(p, n, r, graph, ambassador, burnlist):
    pending = [ambassador]
    seen = set(burnlist)
    while pending:
        v = pending.pop()
        if v in seen:
            continue
        seen.add(v)
        burnlist.append(v)
        forward = list(graph[v])
        backward = list(graph.pred[v]) if graph.is_directed() else forward
        total = min(random.binomialvariate(n, p), len(forward))
        back = int(r * total)
        pending.extend(random.sample(forward, total - back))
        pending.extend(random.sample(backward, min(back, len(backward))))


generateForestFireNetwork = generateForrestFireNetwork

if __name__ == "__main__":

    def main(p, r, orphan, steps, undirected):
        generateForestFireNetwork(p, r, orphan, steps, not undirected)

    cli(
        main,
        [
            ("forward", float),
            ("backward", float),
            ("orphan", float),
            ("steps", int),
        ],
        ["undirected"],
    )
