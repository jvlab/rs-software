"""
Runs one geometric-model fit (scripts/model_fitting.py, run) in a fresh Python process.

The fitting entry point can be called only once per Python process: a second call in the same
process hangs (each call starts a new multiprocessing manager and a logging listener thread
before forking its worker pool). The characterization tests therefore run each fit through this
module, with `python -m src.rs_py.tests.fit_in_subprocess`, from the repository root.

Usage:
    python -m src.rs_py.tests.fit_in_subprocess <choice_file> <output_dir> [<seed>] [--twice]

The fit uses 1 and 2 dimensions and 300 iterations, enough to exercise the whole stage in a few
seconds, and seeds Python's and NumPy's random generators so that the result is reproducible.
With --twice, the same fit is run a second time in the same process (to show the hang).
"""

import contextlib
import io
import os
import random
import sys

import numpy as np

FIT_PARAMS = {
    "exp_name": "image",
    "subject": "S4",
    "model_dimensions": [1, 2],
    "max_iterations": 300,
}


def fit(choice_file, output_dir, seed=0):
    """Fit the models for one choice file into output_dir, with fixed random seeds."""
    from src.rs_py.scripts import model_fitting

    random.seed(seed)
    np.random.seed(seed)
    params = dict(FIT_PARAMS, filepath=choice_file, output_dir=output_dir)
    with contextlib.redirect_stdout(io.StringIO()):
        model_fitting.run(params)


def main(argv):
    twice = "--twice" in argv
    args = [a for a in argv if a != "--twice"]
    choice_file, output_dir = args[0], args[1]
    seed = int(args[2]) if len(args) > 2 else 0
    fit(choice_file, output_dir, seed)
    if twice:
        fit(choice_file, output_dir, seed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
