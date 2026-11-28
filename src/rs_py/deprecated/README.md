# Deprecated code, kept for review

These files are kept for their author to review: to delete them, or to rework them (see issue #63,
"curved spaces - add demo and script"). They are not part of the package: this folder has no
`__init__.py`, so it is not imported, not tested and not measured for coverage, and it is not
shipped when the package is installed.

None of them can be imported as they are, and nothing else in the repository uses them.

| File | Was in | What it is | Why it cannot be imported |
|---|---|---|---|
| `compare_curved_space_models.py` | `model/` | Compares curvatures (hyperbolic, spherical) on surrogate data sets; its docstring says "DEPRECATED - DO NOT USE" | `import fit_geometric_models as rs` treats a file of the `model` folder as a top-level module |
| `run_curved_space_model_fitting.py` | `scripts/` | Script that calls `compare_curved_space_models.run` | imports `compare_curved_space_models` from `model/` (relative import) |
| `rs_fit_curvature_models.py` | `demos/` | Demo that calls `compare_curved_space_models.run` | imports `read_in_params` from `utils/helpers.py`, which no longer exists, and `compare_curved_space_models` |

Moved here on 2026-11-26, during the reorganization of the repository (step 1.7 of the
migration plan), with `git mv`, so `git log --follow` shows their history.
