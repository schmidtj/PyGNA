"""
UserExtraction base class.  Used for generating user defined
models to input into PyGNA.

"""

__author__ = """\n""".join(
    [
        "Jeffrey Schmidt (jschmid1@binghamton.edu",
        "Benjamin Bush (benjaminjamesbush@gmail.com)",
        "Hiroki Sayama (sayama@binghamton.edu)",
    ]
)

__all__ = ["UserExtractions"]


#    Copyright (C) 2012 by
#    Jeffrey Schmidt <jschmid1@binghamton.edu>
#    Benjamin Bush <benjaminjamesbush@gmail.com>
#    Hiroki Sayama <sayama@binghamton.edu>
#    All rights reserved.
#    BSD license.

from inspect import isfunction
from types import FunctionType

import networkx as nx

from . import Model


def _score(function, graph, subgraph, state):
    """Sum node weights using the original zero-argument model syntax."""
    names = set(function.__code__.co_names)
    between = (
        nx.betweenness_centrality(graph)
        if names & {"bCentrality", "betweennessCentrality"}
        else {}
    )
    close = (
        nx.closeness_centrality(graph)
        if names & {"cCentrality", "closenessCentrality"}
        else {}
    )
    total = 0
    for node in subgraph:
        # Bind properties in a private namespace without rewriting source or
        # modifying the user's module globals.
        props = dict(
            G=graph, nodeID=node, stateName=state, degree=graph.degree(node)
        )
        if between:
            props["bCentrality"] = props["betweennessCentrality"] = between[
                node
            ]
        if close:
            props["cCentrality"] = props["closenessCentrality"] = close[node]
        if graph.is_directed():
            props.update(
                inDegree=graph.in_degree(node),
                outDegree=graph.out_degree(node),
            )
        elif "clustering" in names:
            props["clustering"] = nx.clustering(graph, node)
        if state is not None:
            props["state"] = graph.nodes[node][state]
            props["neighborStates"] = [
                graph.nodes[v][state] for v in graph[node]
            ]
            if graph.is_directed():
                props["inNeighborStates"] = [
                    graph.nodes[v][state] for v in graph.pred[node]
                ]
                props["outNeighborStates"] = props["neighborStates"]
        weight = FunctionType(
            function.__code__,
            function.__globals__ | props,
            function.__name__,
            function.__defaults__,
            function.__closure__,
        )
        total += weight()
    return total


class UserExtractions:
    def __init__(self):
        self.models = []

    def getModels(self):
        return self.models

    def buildModels(self):
        """Register each public node scoring function on the subclass."""
        for name in sorted(set(dir(type(self))) - set(dir(UserExtractions))):
            function = getattr(type(self), name)
            if name.startswith("_") or not isfunction(function):
                continue

            def score(graph, subgraph, state, fn=function):
                return _score(fn, graph, subgraph, state)

            self.models.append(Model.Model(score, name))
