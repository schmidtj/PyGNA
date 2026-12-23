import argparse
import copy
import random

import networkx as nx

from PyGNA import NetworkFrames


def generateSimpleGNA(timesteps, startingNodes, startingEdges):
    # graph = nx.DiGraph(name='Test Network')
    graph = nx.Graph(name="Test Network")
    myNetworkFrames = NetworkFrames.NetworkFrames()

    for nodes in range(startingNodes):
        addNodeSimple(graph, nodes)

    if not 0 <= startingEdges <= startingNodes * (startingNodes - 1) // 2:
        raise ValueError("Impossible starting edge count")
    graph.add_edges_from(
        nx.gnm_random_graph(startingNodes, startingEdges, seed=random).edges
    )
    myNetworkFrames.addGraph(graph)

    for timestep in range(timesteps):
        if not graph:
            break
        randNode = list(graph)[random.randint(0, len(graph.nodes()) - 1)]
        if randNode % 2 == 0:
            # If 'state' == 0 add node
            if graph.nodes[randNode]["state"] == 0:
                newNode = max(graph) + 1
                addNodeSimple(graph, newNode)
            elif graph.nodes[randNode]["state"] == 1:
                delNode(graph, randNode)
        elif randNode % 3 == 0:
            changeMe = list(graph)[random.randint(0, len(graph.nodes()) - 1)]
            changeNodeState(graph, changeMe)

        randEdge = 0
        if len(graph.edges()) > 0:
            randEdge = random.randint(0, len(graph.edges()) - 1)
        if randEdge % 2 == 0:
            addEdge(graph)
        else:
            delEdge(graph, randEdge)

        myNetworkFrames.addGraph(graph)

    myNetworkFrames.writeGraphs("simpleNetwork.graphML")
    return myNetworkFrames


def generateBinaryStateGNA(timesteps, rule=""):
    graph = nx.Graph()
    addNode(graph, 0, 0)
    myNetworkFrames = NetworkFrames.NetworkFrames()
    myNetworkFrames.addGraph(graph)
    replacementRules = {}
    if rule != "":
        digits = str(rule).zfill(4)
        if len(digits) != 4 or not digits.isdecimal():
            raise ValueError("Use a four-digit rule")
        replacementRules = {
            (1, 1): int(digits[0]),
            (1, 0): int(digits[1]),
            (0, 1): int(digits[2]),
            (0, 0): int(digits[3]),
        }
    else:
        replacementRules = {
            (0, 0): random.randint(0, 9),
            (0, 1): random.randint(0, 9),
            (1, 0): random.randint(0, 9),
            (1, 1): random.randint(0, 9),
        }
    for time in range(timesteps):
        if len(graph.nodes()) > 0:
            randNode = list(graph)[random.randint(0, len(graph.nodes()) - 1)]
            replace(
                graph, randNode, replacementRules[getTuple(graph, randNode)]
            )
            myNetworkFrames.addGraph(graph)
        else:
            break

    myNetworkFrames.writeGraphs("BinaryState.graphML")
    return myNetworkFrames


def getTuple(graph, node):
    nodeState = graph.nodes[node]["state"]
    majority = nodeState
    if len(graph.edges()) > 0:
        for nodes in graph.adj[node]:
            if nodes in graph.nodes:
                if graph.nodes[nodes]["state"] == 0:
                    majority -= 1
                else:
                    majority += 1
        if majority == 0:
            majority = random.randint(0, 1)
        else:
            majority = 0 if majority < 0 else 1

    return (nodeState, majority)


def replace(graph, node, rewritingMethod):
    if rewritingMethod == 0:
        graph.remove_node(node)
    elif rewritingMethod == 1:
        return
    elif rewritingMethod == 2:
        graph.nodes[node]["state"] = (
            0 if graph.nodes[node]["state"] == 1 else 1
        )
    elif rewritingMethod == 3:
        duplicateNodes(graph, node, 2, 0)
    elif rewritingMethod == 4:
        duplicateNodes(graph, node, 2, 1)
    elif rewritingMethod == 5:
        duplicateNodes(graph, node, 2, 2)
    elif rewritingMethod == 6:
        duplicateNodes(graph, node, 3, 0)
    elif rewritingMethod == 7:
        duplicateNodes(graph, node, 3, 1)
    elif rewritingMethod == 8:
        duplicateNodes(graph, node, 3, 3)
    elif rewritingMethod == 9:
        duplicateNodes(graph, node, 3, 2)


def duplicateNodes(graph, node, dup, divideType):
    originalEdges = copy.deepcopy(graph.adj[node])
    for edges in originalEdges:
        graph.remove_edge(node, edges)
    newNodes = []
    dups = 1
    unique = getUniqueNodeIdentifier(graph)
    while dups < dup:
        newNodes.append(unique)
        unique += 1
        dups += 1

    # Preserver node state
    if divideType == 0:
        for nodes in newNodes:
            addNode(graph, nodes, graph.nodes[node]["state"])
    # Invert node states
    elif divideType == 1:
        invert = 0 if graph.nodes[node]["state"] == 1 else 1
        for nodes in newNodes:
            addNode(graph, nodes, invert)
    # Invert one node state
    elif divideType == 2:
        invert = 0 if graph.nodes[node]["state"] == 1 else 1
        initial = graph.nodes[node]["state"] if dup == 3 else invert
        for nodes in newNodes:
            addNode(graph, nodes, initial)
            initial = 0 if initial == 1 else 1
    # invert two node states
    elif divideType == 3:
        initial = graph.nodes[node]["state"]
        flipped = 0
        for nodes in newNodes:
            addNode(graph, nodes, initial)
            if flipped == 0:
                initial = 0 if initial == 1 else 1
            flipped = 1

    # Prepare list for edge connection section
    newNodes.append(node)

    # Distribute original edges
    nodeTarget = 0
    for edges in originalEdges:
        graph.add_edge(newNodes[nodeTarget], edges)
        if nodeTarget == len(newNodes) - 1:
            nodeTarget = 0
        else:
            nodeTarget += 1

    # Connect new nodes to eachother
    start = 0
    end = 1
    while start <= len(newNodes) - 1:
        graph.add_edge(newNodes[start], newNodes[end])
        start += 1
        end += 1
        if end > len(newNodes) - 1:
            end = 0


def getUniqueNodeIdentifier(graph):
    returnValue = 0
    if len(graph.nodes()) > 0:
        returnValue = max(graph)
        returnValue += 1
        while returnValue in graph.nodes:
            returnValue += 1
    return returnValue


def addNodeSimple(graph, node):
    nodeState = random.randint(0, 1)
    graph.add_node(node, state=nodeState)


def addNode(graph, node, stateval):
    graph.add_node(node, state=stateval)


def changeNodeState(graph, node):
    if graph.nodes[node]["state"] == 0:
        graph.nodes[node]["state"] = 1
    else:
        graph.nodes[node]["state"] = 0


def delNode(graph, node):

    graph.remove_node(node)


def addEdge(graph):
    choices = list(nx.non_edges(graph))
    if choices:
        graph.add_edge(*random.choice(choices))


def delEdge(graph, edge):
    remove = list(graph.edges)[edge]
    graph.remove_edge(remove[0], remove[1])


def readNetworks():
    myInNetworks = NetworkFrames.NetworkFrames()
    myOutNetworks = NetworkFrames.NetworkFrames()
    myInNetworks.readGraphML("output.graphML")
    fileNum = 1
    for network in myInNetworks.getInputNetworks():
        fileName = "output" + str(fileNum) + ".graphML"
        myOutNetworks.addGraph(network)
        myOutNetworks.writeGraphs(fileName)
        myOutNetworks.clearInputNetworks()
        fileNum += 1


def cli(function, arguments, flags=()):
    parser = argparse.ArgumentParser(description=function.__doc__)
    for name, kind in arguments:
        parser.add_argument(name, type=kind)
    for name in flags:
        parser.add_argument("--" + name, action="store_true")
    parser.add_argument("--seed", type=int)
    args = vars(parser.parse_args())
    random.seed(args.pop("seed"))
    values = [args[name] for name, _ in arguments]
    values.extend(args[name.replace("-", "_")] for name in flags)
    function(*values)


def preferential(start, count, steps, mode):
    """Grow by sampling distinct eligible targets proportional to degree."""
    if start < 1 or not 0 <= count <= start or steps < 0:
        raise ValueError(
            "Require positive start, 0 <= edges <= start and nonnegative steps"
        )
    graph = nx.Graph()
    frames = NetworkFrames.NetworkFrames()
    key = "value" if mode == "degree" else "state"
    for v in range(start + steps):
        state = random.randrange(2) if mode else None
        targets = list(graph)
        if mode == "selected":
            targets = [u for u in graph if graph.nodes[u][key] == 1]
        elif mode == "degree" and state == 0:
            targets = [u for u in graph if graph.nodes[u][key] == 0]
        graph.add_node(v, **({key: state} if mode else {}))
        if v >= start:
            for _ in range(min(count, len(targets))):
                weights = [graph.degree(u) for u in targets]
                u = random.choices(targets, weights if any(weights) else None)[
                    0
                ]
                targets.remove(u)
                graph.add_edge(v, u)
                if mode == "degree" and state:
                    graph.nodes[u][key] = 1
        if v >= start - 1:
            frames.addGraph(graph)
    return frames


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int)
    commands = parser.add_subparsers(dest="mode", required=True)
    simple = commands.add_parser("simple")
    for arg in ("steps", "nodes", "edges"):
        simple.add_argument(arg, type=int)
    binary = commands.add_parser("binary")
    binary.add_argument("steps", type=int)
    binary.add_argument("--rule", default="")
    args = parser.parse_args()
    random.seed(args.seed)
    if args.mode == "simple":
        generateSimpleGNA(args.steps, args.nodes, args.edges)
    else:
        generateBinaryStateGNA(args.steps, args.rule)
