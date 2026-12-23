from PyGNA.tests.networkGenerator import cli, preferential


def generateDegreeState(numStartingNodes, edgesPer, timestep):
    """State zero selects zero targets. State one converts chosen targets to one."""
    frames = preferential(numStartingNodes, edgesPer, timestep, "degree")
    frames.writeGraphs("DegreeState.graphML")
    return frames


if __name__ == "__main__":
    cli(generateDegreeState, [("nodes", int), ("edges", int), ("steps", int)])
