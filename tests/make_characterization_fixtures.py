"""
Writes fixtures/characterization_s4.json: the values of the fit (stage 3 of the pipeline) of the
S4 example dataset that test_characterization_pipeline.py pins, in
test_stage3_matches_the_pinned_values. The dataset is described in that file.

Run from the repository root, only when a change of these values is intended (for example after
a fix that changes the fit), and list the changed values in the pull request:

    PYTHONPATH=src python tests/make_characterization_fixtures.py

The fit is the one of fit_in_subprocess.py (dimensions 1 and 2, 300 iterations, seed 0).
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import scipy.io as sio
from scipy.spatial.distance import pdist

REPO_ROOT = Path(__file__).resolve().parents[1]
FIT_SCRIPT = Path(__file__).resolve().parent / "fit_in_subprocess.py"
SAMPLE_COMBINED = REPO_ROOT / "examples" / "samples" / "choice_files" / "image_choices_S4.mat"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "characterization_s4.json"


def main():
    with tempfile.TemporaryDirectory() as out:
        subprocess.run([sys.executable, str(FIT_SCRIPT), str(SAMPLE_COMBINED), out],
                       cwd=REPO_ROOT, env=dict(os.environ, PYTHONPATH=str(REPO_ROOT / "src")),
                       check=True, capture_output=True)
        fit = sio.loadmat(Path(out) / "image_coords_S4.mat", squeeze_me=True)
    coords = {d: np.atleast_2d(fit[f"dim{d}"]).reshape(37, -1) for d in ("1", "2")}
    pinned = {
        "description": "fit (stage 3 of the pipeline) of the S4 example dataset: dimensions 1 and 2, "
                       "300 iterations, seed 0 (written by make_characterization_fixtures.py)",
        "rawLLs": np.atleast_1d(fit["rawLLs"]).tolist(),
        "biasEstimate": np.atleast_1d(fit["biasEstimate"]).tolist(),
        "rms_distance": {d: float(np.sqrt(np.mean(pdist(c) ** 2))) for d, c in coords.items()},
        "coordinates": {"2": coords["2"].tolist()},
    }
    FIXTURE.parent.mkdir(exist_ok=True)
    FIXTURE.write_text(json.dumps(pinned, indent=1) + "\n")
    print(f"wrote {FIXTURE}")


if __name__ == "__main__":
    main()
