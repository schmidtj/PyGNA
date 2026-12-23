from operator import eq
import math
import networkx as nx
import copy
from itertools import groupby
import itertools
import random
import sys
from operator import itemgetter
from functools import cmp_to_key
from functools import reduce

__author__ = """\n""".join(['Jeffrey Schmidt (jschmid1@binghamton.edu',
                            'Hiroki Sayama (sayama@binghamton.edu)'])

__all__ = ['getSubgraphFrequency','findSubgraphInstances','BhattacharyyaDistance',
           'generateCumulativeDegDist','isIsomorphic']

class utility(object):
    def __init__(self):
        sys.setrecursionlimit(10000)
        self.state = None

    def getSubgraphFrequency(self, Graph, subgraph, symbreak=True):
        return len(self.findSubgraphInstances(Graph, subgraph))

    @staticmethod
    def _matcher(host, pattern):
        iso = nx.algorithms.isomorphism
        cls = iso.DiGraphMatcher if host.is_directed() else iso.GraphMatcher
        return cls(host, pattern, node_match=eq, edge_match=eq)

    def findSubgraphInstances(self, Graph, subgraph, symbreak=True):
        """Return pattern-to-host mappings, optionally once per vertex set."""
        if Graph.is_directed() != subgraph.is_directed():
            return []
        matcher = self._matcher(Graph, subgraph)
        seen = set()
        result = []
        for mapping in matcher.subgraph_isomorphisms_iter():
            if symbreak:
                vertices = frozenset(mapping)
                if vertices in seen:
                    continue
                seen.add(vertices)
            result.append({v: u for u, v in mapping.items()})
        return result

    def symmetryConditions(self, subgraph):
        ''' Symmetry breaking condition function defined in:
        Ribeiro, P., Silva, F. "G-Tries: an efficient data structure for discovering network motifs."
        '''
        conditions = []
        # Find all the automorphisms of the subgraph
        aut = self.findSubgraphInstances(subgraph, subgraph, False)
        # Generate symmetry breaking conditions
        while len(aut) > 1:
            m = min([x for y in aut for x in list(y.keys()) if y[x] != x])
            for v in set([x[m] for x in aut if x[m] != m]):
                conditions.append((m,v))
            aut = [x for x in aut if x[m] == m]
        return conditions

    def isomorphicExtensions(self, mapDict, Graph, subgraph, conditions, symbreak=True):
        ''' Grochow-Kellis Algorithm defined in
        Grochow, J., Kellis, M. "Network motif discovery using subgraph enumeration and symmetry-breaking."
        '''
        isomorphs = []
        # If all the nodes of the query subgraph "subgraph" exist in the dictionary
        # append this isomorphic dictionary mapping to the list and return
        if reduce(lambda x, y: x and y, [x in list(mapDict.keys()) for x in subgraph.nodes()]):
            isomorphs.append(mapDict)
            return isomorphs

        # Look for candidates that have neighbors in the domain
        constrainedNeighbor = 0
        candidates = []
        candList = [x for x in subgraph.nodes() if x not in list(mapDict.keys())]
        for candidate in candList:
            for neighbor in subgraph.neighbors(candidate):
                if neighbor in list(mapDict.keys()):
                    candidates.append(candidate)
                    break
        if len(candidates) > 1:
            #Sort by degree then largest neighborhood degree sequence
            candidates = sorted(candidates,
                                key=cmp_to_key(lambda x,y: subgraph.degree(x) - subgraph.degree(y)),
                                reverse=True)
            '''candidates = sorted(candidates,
                                cmp=lambda x,y:sum([subgraph.degree(i) for i in subgraph.neighbors(x)]) -
                                sum([subgraph.degree(j) for j in subgraph.neighbors(y)]),
                                reverse=True)'''
        if candidates == []:
            neighbors = []
            [neighbors.extend(x) for x in [subgraph.neighbors(y) for y in list(mapDict.keys())]]
            neighbors = set(neighbors) - set(mapDict.keys())
            constrainedNeighbor = list(neighbors)[0] if len(neighbors) > 0 else random.choice(candList)
        else:
            constrainedNeighbor = candidates[0]

        # Identify all neighbors in the range
        neighbors = []
        # Find all the Graph neighbors of the current range of mapDict
        [neighbors.extend(x) for x in [Graph.neighbors(y) for y in list(mapDict.values())]]
        if Graph.is_directed():
            [neighbors.append(x) for x in Graph.nodes() for y in list(mapDict.values()) if y in Graph.adj[x]]
        # Don't consider the neighbors that already exist in the range
        neighbors = set(neighbors) - set(mapDict.values())
        if ( (len(neighbors) < 1 and len(Graph.nodes()) > len(list(mapDict.values()))) or
             0 in list(dict(subgraph.degree).values())):
            neighbors = set(Graph.nodes()) - set(mapDict.values())
            #print "Fixed!"

        issue = False
        for rangeneighbors in neighbors:
            # Skip candidate if the degree of the node in the graph is less than the degree of the node in the subgraph or
            # if the states are incompatable
            stateTest = False if not self.state else Graph.nodes[rangeneighbors][self.state] != subgraph.nodes[constrainedNeighbor][self.state]
            degreeTest = (Graph.in_degree(rangeneighbors) < subgraph.in_degree(constrainedNeighbor) and
                                          Graph.out_degree(rangeneighbors) < subgraph.out_degree(constrainedNeighbor)) if Graph.is_directed() else (Graph.degree(rangeneighbors) < subgraph.degree(constrainedNeighbor))
            if degreeTest or stateTest:
                continue

            for key in list(mapDict.keys()):
                if not (subgraph.has_edge(constrainedNeighbor, key) == Graph.has_edge(rangeneighbors, mapDict[key]) and
                    subgraph.has_edge(key, constrainedNeighbor) == Graph.has_edge(mapDict[key], rangeneighbors)):
                    issue = True

            for key in list(mapDict.keys()):
                if (subgraph.has_edge(constrainedNeighbor, key) and Graph.has_edge(rangeneighbors, mapDict[key]) and
                    subgraph.adj[constrainedNeighbor][key] != Graph.adj[rangeneighbors][mapDict[key]]) or \
                   (subgraph.has_edge(key, constrainedNeighbor) and Graph.has_edge(mapDict[key], rangeneighbors) and
                    subgraph.adj[key][constrainedNeighbor] != Graph.adj[mapDict[key]][rangeneighbors]):
                    issue = True

            if symbreak:
                # Apply symmetry breaking conditions
                breaking = [x for x in conditions if constrainedNeighbor in x]
                for condition in breaking:
                    if constrainedNeighbor == condition[0] and condition[1] in mapDict:
                        issue = True if rangeneighbors > mapDict[condition[1]] else issue
                    elif constrainedNeighbor == condition[1] and condition[0] in mapDict:
                        issue = True if mapDict[condition[0]] > rangeneighbors else issue

            # Skip candidate if any issues were found
            if issue:
                issue = False
                continue

            # Create a new map, add the new candidate, recursively call IsomorphicExtensions
            newMap = copy.deepcopy(mapDict)
            newMap[constrainedNeighbor] = rangeneighbors
            isomorphs.extend(self.isomorphicExtensions(newMap, Graph, subgraph,conditions, symbreak))

        # return a list of the isomorphs (also remove empty lists)
        return [x for x in isomorphs if x]

    def lexicographicallySmallestLabeling(self, graph):
        automorphs = self.findSubgraphInstances(graph, graph, False)

        #Remove trivial automorph, i.e., graph = graph
        if len(automorphs) > 1:
            for aut in automorphs:
                trivial = True
                for key in aut.keys():
                    if key != aut[key]:
                        trivial = False
                        break
                if trivial:
                    automorphs.remove(aut)
                    break

        adjacency_strings = [(aut, nx.to_numpy_array(nx.relabel_nodes(graph, aut, copy=True)).tobytes()) for aut in automorphs]
        adjacency_strings = sorted(adjacency_strings, key=itemgetter(1))

        return adjacency_strings[0][0]

    def lexicographicallyLargestLabeling(self, graph):
        automorphs = self.findSubgraphInstances(graph, graph, False)

        #Remove trivial automorph, i.e., graph = graph
        if len(automorphs) > 1:
            for aut in automorphs:
                trivial = True
                for key in aut.keys():
                    if key != aut[key]:
                        trivial = False
                        break
                if trivial:
                    automorphs.remove(aut)
                    break

        adjacency_strings = [(aut, nx.to_numpy_array(nx.relabel_nodes(graph, aut, copy=True)).tobytes()) for aut in automorphs]
        adjacency_strings = sorted(adjacency_strings, key=itemgetter(1),reverse=True)

        return adjacency_strings[0][0]

    def BhattacharyyaDistance(self, pList, qList):
        returnVal = 0.
        try:
            returnVal = math.log(self.BhattacharyyaCoefficient(pList, qList)) * -1
        except ValueError:
            pass

        return  returnVal

    def BhattacharyyaCoefficient(self, pList, qList):
        assert(len(pList) == len(qList))

        returnValue = 0.
        index = 0
        while index < len(qList):
            returnValue += math.sqrt(pList[index]*qList[index])
            index += 1
        return returnValue

    def generateCumulativeDegDist(self, network):
        cumulative_deg = []
        deg_seq = sorted(dict(network.degree).values())
        freq_seq = dict((key, float(len(list(group)))) for key, group in groupby(deg_seq))
        sumVal = sum(freq_seq.values())

        cum_sum = 0
        for key in freq_seq.keys():
            cumulative_deg.append(sum([freq_seq[x] for x in freq_seq.keys() if x >= key])/sumVal)

        return [list(freq_seq.keys()), cumulative_deg]

    def processCumDegreeForBD(self, firstCumDegreeDist, secondCumDegreeDist):
        firstSumVal = sum(firstCumDegreeDist[1])
        secondSumVal = sum(secondCumDegreeDist[1])
        setOne = set(firstCumDegreeDist[0])
        setTwo = set(secondCumDegreeDist[0])
        diff = setOne.symmetric_difference(setTwo)

        for x in list(diff):
            if x not in firstCumDegreeDist[0]:
                firstCumDegreeDist[0].append(x)
                firstCumDegreeDist[0] = sorted(firstCumDegreeDist[0])
                index = firstCumDegreeDist[0].index(x)
                firstCumDegreeDist[1].insert(index, 0.)
            if x not in secondCumDegreeDist[0]:
                secondCumDegreeDist[0].append(x)
                secondCumDegreeDist[0] = sorted(secondCumDegreeDist[0])
                index = secondCumDegreeDist[0].index(x)
                secondCumDegreeDist[1].insert(index, 0.)

        firstConvert = [float(x/firstSumVal) for x in firstCumDegreeDist[1]]
        secondConvert = [float(x/secondSumVal) for x in secondCumDegreeDist[1]]

        return [firstConvert,secondConvert]


    def isIsomorphic(self, G1, G2, returnList=False):
        if G1.is_directed() != G2.is_directed():
            return [] if returnList else False
        matcher = self._matcher(G2, G1)
        if not returnList:
            return matcher.is_isomorphic()
        mapping = next(matcher.isomorphisms_iter(), None)
        return [] if mapping is None else tuple(mapping[v] for v in G2)

    isIsomorphicFast = isIsomorphic

if __name__ == "__main__":
    from . import graphMLRead
    from . import Rewriting
    util = utility()
    rewrite = Rewriting.Rewriting()
    #Graph = graphMLRead.read_graphml("generatedOutputMeanNetwork.graphML")
    #subgraph = graphMLRead.read_graphml("UniqueExtractedSubgraphs.graphML")
    #Graph = nx.read_graphml("nonisomorphicInputGraph.graphML")
    #subgraph = nx.read_graphml("nonisomorhicUES.graphML")
    #print util.getSubgraphFrequency(Graph, subgraph)
    Graph = nx.read_graphml("isoFailureGraph_1_of_2.graphML")
    subgraph = nx.read_graphml("isoFailureGraph_2_of_2.graphML")
    print(util.getSubgraphFrequency(Graph, subgraph))
    '''nonIsoFound = False
    count = 0
    for inputGraph in Graph:
        count += 1
        print count
        for subgraphs in subgraph:
            isomorphs = util.findSubgraphInstances(inputGraph, subgraphs)
            if isomorphs == []:
                nonIsoFound = True
                print "Empty Morphs"
                nx.write_graphml(inputGraph, "emptyIsomorphicInputGraph.graphML")
                nx.write_graphml(subgraphs, "emptyNonisomorhicUES.graphML")
            isoGraphList = []
            for iso in isomorphs:
                isoGraphList.append(inputGraph.subgraph(iso.values()))
            for graphs in isoGraphList:
                if not rewrite.isIsomorphic(subgraphs, graphs):
                    nonIsoFound = True
                    print "Number of isomorphic graphs: " + str(len(isoGraphList))
                    nx.write_graphml(inputGraph, "nonisomorphicInputGraph.graphML")
                    nx.write_graphml(subgraphs, "nonisomorhicUES.graphML")
                    nx.write_graphml(graphs, "nonisomorhicCandidate.graphML")
                    break
            if nonIsoFound:
                break
        if nonIsoFound:
            break'''
