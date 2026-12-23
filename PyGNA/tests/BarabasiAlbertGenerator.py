from PyGNA.tests.networkGenerator import cli, preferential


def generateBarabasiAlbert(
    numStartingNodes, edgesPer, timestep, stateSelect=False
):
    """Attach to existing nodes by degree, optionally restricting targets to state one."""
    frames = preferential(
        numStartingNodes,
        edgesPer,
        timestep,
        "selected" if stateSelect else None,
    )
    frames.writeGraphs(
        "BAPlusState.graphML" if stateSelect else "BarabasiAlbert.graphML"
    )
    return frames


if __name__ == "__main__":
    cli(
        generateBarabasiAlbert,
        [("nodes", int), ("edges", int), ("steps", int)],
        ["state-select"],
    )
