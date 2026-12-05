# World files

`seed_00.json` to `seed_29.json` hold the worlds of the seeds 0 to 29 (SPEC.md A10.1). The world of a seed is its graph, its ten tasks and the initial states of the tasks (SPEC.md A10.2). Each file is JSON with these keys:

- `seed`: the seed.
- `graph.order`: the 10 variables, earliest first.
- `graph.edges`: one entry per edge. An edge runs from the strong property of `parent` to the property `child_property` of `child` and has the weight `weight` (SPEC.md A1).
- `tasks`: the variables of each task, task 1 first. Tasks 1 to 5 are the training tasks and tasks 6 to 10 the held-out tasks (SPEC.md A4).
- `initial_states`: 30 values for each task, task 1 first, one value per pair (SPEC.md A2.2).

Variable index i is the variable V(i+1), so 0 is V1 and 9 is V10. A pair is one variable with one property. It has the index 3 * variable + property, with strong 0, weak 1 and noise 2. For example, pair 7 is V3.weak.

`hashes.txt` has one line per seed, `seed_NN <hash>`. The hash is the sha256 hex digest of `json.dumps(world, sort_keys=True, separators=(",", ":"))`, encoded as ASCII, where `world` is what `json.load` reads from the file. It is a hash of the content, not of the file, so line endings do not change it.

To make the files again, run `python scripts/make_worlds.py` with the packages of `requirements.lock`. The numpy version matters (SPEC.md A10.8).

The tests in `tests/test_world_files.py` compare these files with the code. If a change of the code changes a world, they fail until the files are made again in their own commit (SPEC.md A10.3).
