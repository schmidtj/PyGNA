# PyGNA

PyGNA learns how networks change over time. Each GraphML file holds a
sequence of snapshots. PyGNA compares consecutive snapshots, extracts
local changes, and uses G-Trie to find places where a rule can apply.

## Run the tutorial

Use a virtual environment with Python 3.12 or newer. The example was tested
on Python 3.15.3 with NetworkX 3.7. From this checkout with G-Trie alongside it,
install both local packages together.

```sh
python -m pip install ../G-Trie .
python -m PyGNA.tutorial.PyGNA_Tutorial --steps 3 --seed 42 --output demo
```

Alternatively, install both supplied wheels with
`python -m pip install wheels/*.whl` from their parent directory.
Choose a fresh output directory for each run. On a headless machine set
`MPLBACKEND=Agg` in the environment.

Follow [the executable tutorial](PyGNA/tutorial/PyGNA_Tutorial.py) in order.

1. Start with four isolated nodes. Each arrival attaches to two different
   nodes, favoring higher degree. When all weights are zero, selection is
   uniform. Inspect the four snapshots in `BarabasiAlbert.graphML`.
2. Read `changes.graphml` back and reconstruct the snapshots. The tutorial
   checks node and edge attributes as well as connectivity.
3. Compare uniform, degree and closeness scores. The highest cumulative log
   likelihood wins for this sample. Try a different seed before drawing
   conclusions about the model. To add another hypothesis, define a
   zero-argument method in AttachmentModels that returns a nonnegative
   weight. PyGNA supplies degree, bCentrality, cCentrality and clustering.
   Stateful inputs also provide state and neighborStates. Directed inputs
   provide inDegree and outDegree.
4. Run a separate motif simulation. Each arrival creates a three-node path
   in the change graph. G-Trie finds that motif, then finds pairs of
   unconnected nodes where PyGNA can apply the learned rule. The score
   winner does not control this simulation.
5. Open `summary.json` and compare the counts with `simulated.graphml`.
   Expect 4, 5, 6 and 7 nodes and 0, 2, 4 and 6 edges. Individual endpoints
   may differ. The numbered PDF charts compare observed and simulated data
   after each step.

## Generate your own snapshots

Run these commands from a scratch directory after installation. Each writes
a fixed filename in the current directory and replaces any previous file
with that name. Avoid running in the source fixture directory. Add
`--help` for arguments. Change `--seed` to generate another sample.

```sh
python -m PyGNA.tests.BarabasiAlbertGenerator 4 2 5 --seed 7
python -m PyGNA.tests.BarabasiAlbertGenerator 4 2 5 --state-select --seed 7
python -m PyGNA.tests.DegreeStateGenerator 5 3 4 --seed 7
python -m PyGNA.tests.ErdosRenyiGenerator 4 6 --seed 7
python -m PyGNA.tests.StateBasedNetworkGenerator 4 --seed 7
python -m PyGNA.tests.ForestFireModelGenerator 0.4 0.3 0 8 --seed 7
python -m PyGNA.tests.ForestFireModelGenerator 0.4 0.3 0 8 --undirected --seed 7
python -m PyGNA.tests.networkGenerator --seed 7 simple 5 6 4
python -m PyGNA.tests.networkGenerator --seed 7 binary 4 --rule 6789
```

Both forest-fire variants write ForestFire.graphML. State-constrained
attachment can add fewer links when too few nodes qualify. Binary rules
give one action for each node-state and neighborhood-majority pair in
the order 11, 10, 01, 00. See replace() in networkGenerator.py for actions.

The built-in motif library handles undirected three- and four-node patterns.
A generator can produce valid snapshots without an eligible motif, for
example a single edge change or a directed change. In that case use frame
compression and analysis independently. Sampling raises ValueError when
there is no eligible motif. Automatic empty matches are disabled in PyGNA.

## Verify the installation

From the PyGNA checkout, run the following after reinstalling any changes.

```sh
python -m unittest discover -s tests -v
python -m PyGNA.tests.test
```

The historical Windows installers in dist predate the Python 3 migration.
