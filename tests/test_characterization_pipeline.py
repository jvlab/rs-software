"""
Characterization tests of the repspaces pipeline: they record what the pipeline produces today, so
that a reorganization of the code can be checked to give the same results, and so that any later
change in the results is a deliberate one (the pinned values are then regenerated on purpose).

The pipeline has three stages, each with a run(params) entry point:
    stage 1: raw ranking judgments --> detailed choice file   (scripts/write_choice_file_detailed.py)
    stage 2: detailed choice file  --> combined choice file   (scripts/write_choice_file.py)
    stage 3: combined choice file  --> fitted models          (scripts/model_fitting.py)

Dataset: the example data in examples/samples, participant S4 of the animal similarity study
(Waraich and Victor, J. Neurosci. 2024), "image" paradigm. The stimuli are 37 animals. On each
trial the participant saw a reference animal and 8 others, and clicked the 8 in order of
similarity to the reference. There are 10 sessions, 1110 trials in total (222 distinct trials,
each shown 5 times). The raw responses are in examples/samples/unprocessed_ranking_judgments/S4; the
outputs of the lab's older analysis code, used as a reference, are in examples/samples/choice_files
and examples/samples/models.

Where possible the expected values are derived independently: from the raw data, and from the
older analysis. Values that depend on the fit are pinned in fixtures/characterization_s4.json,
written by make_characterization_fixtures.py; regenerate it only when a change of these values
is intended.

Stage 3 runs in a subprocess (fit_in_subprocess.py), because the fitting entry point can be
called only once per Python process.

Log-likelihoods are base-2 and per triad, as in the files written by the older analysis code
(examples/samples/models/S4-image-likelihoods_with_all_trials_sigma_1.0_37_pts.csv).
"""

import ast
import contextlib
import csv
import io
import itertools
import json
import os
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio
from scipy.spatial import procrustes
from scipy.spatial.distance import pdist

from repspaces.scripts import write_choice_file as stage2
from repspaces.scripts import write_choice_file_detailed as stage1

REPO_ROOT = Path(__file__).resolve().parents[1]
FIT_SCRIPT = Path(__file__).resolve().parent / "fit_in_subprocess.py"
SAMPLES = REPO_ROOT / "examples" / "samples"
RAW_S4 = SAMPLES / "unprocessed_ranking_judgments" / "S4"
SAMPLE_COMBINED = SAMPLES / "choice_files" / "image_choices_S4.mat"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "characterization_s4.json"
METADATA = {"exp_name": "image", "subject": "S4", "judgment_type": "triadic"}

# From the older analysis code (CSV above): they depend only on the choices, not on a fit.
BEST_MODEL_LL_S4 = -0.18639713059987925
RANDOM_MODEL_LL = -1.0  # log2(1/2) per triad

TRIADIC_COLNAMES = ["ref", "s1", "s2", "N(D(ref, s1) > D(ref, s2))", "N_Repeats(D(ref, s1) > D(ref, s2))"]


# ---------------------------------------------------------------------------------------------
# helpers


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args)


def raw_trials():
    """
    (reference, clicked stimuli in click order) for every ranking trial of the S4 dataset, in the
    order in which stage 1 numbers the trials: response files sorted by path (sess-01 to sess-10),
    then row by row.
    """
    trials = []
    for path in sorted(RAW_S4.glob("sess-*/*_responses.csv")):
        with open(path, encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                trials.append((row["ref"], ast.literal_eval(row["clicked_stimuli"])))
    return trials


def triads_from_raw_clicks(trials):
    """
    For every ordered triad (ref, s1, s2): how often s1 was judged farther from the reference
    than s2 (s2 was clicked before s1), and how often the triad was shown.
    """
    farther, repeats = Counter(), Counter()
    for ref, clicks in trials:
        position = {stim: i for i, stim in enumerate(clicks)}
        for a, b in itertools.combinations(clicks, 2):
            for s1, s2 in ((a, b), (b, a)):
                repeats[(ref, s1, s2)] += 1
                if position[s2] < position[s1]:
                    farther[(ref, s1, s2)] += 1
    return farther, repeats


def names_of(stim_list):
    return [str(s).strip() for s in np.atleast_1d(stim_list)]


def combined_by_names(path):
    """The rows of a combined choice file, keyed by stimulus names: {(ref, s1, s2): (count, repeats)}."""
    data = sio.loadmat(path, squeeze_me=True)
    if "stim_list" in data:
        names = names_of(data["stim_list"])
    else:
        names = names_of(data["metadata"]["stim_list"].item())
    return {(names[int(r) - 1], names[int(a) - 1], names[int(b) - 1]): (int(n), int(rep))
            for r, a, b, n, rep in data["responses"]}


def run_fit(choice_file, output_dir, *extra, timeout=300):
    """
    Run one fit in a fresh Python process; return the completed process.

    The process runs in its own process group, so that on a timeout the whole group (the fit and
    its worker processes) is killed, and no hung worker is left behind.
    """
    process = subprocess.Popen(
        [sys.executable, str(FIT_SCRIPT), str(choice_file), str(output_dir), *extra],
        cwd=REPO_ROOT, env=dict(os.environ, PYTHONPATH=str(REPO_ROOT / "src")), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        raise
    return subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)


def load_coords(output_dir):
    return sio.loadmat(Path(output_dir) / "image_coords_S4.mat", squeeze_me=True)


# ---------------------------------------------------------------------------------------------
# fixtures: run stages 1 and 2 once, and the stage 3 fit of the sample once, for the module


@pytest.fixture(scope="module")
def stages(tmp_path_factory):
    out = tmp_path_factory.mktemp("pipeline")
    quiet(stage1.run, {"input_path": str(RAW_S4), "output_dir": str(out / "stage1"), "metadata": dict(METADATA)})
    detailed = out / "stage1" / "image_detailed_choices_S4.mat"
    quiet(stage2.run, {"input_path": str(detailed), "output_dir": str(out / "stage2"), "metadata": dict(METADATA)})
    combined = out / "stage2" / "image_choices_S4.mat"
    return {"detailed": detailed, "combined": combined, "dir": out}


@pytest.fixture(scope="module")
def sample_fit(tmp_path_factory):
    out = tmp_path_factory.mktemp("fit")
    result = run_fit(SAMPLE_COMBINED, out)
    assert result.returncode == 0, result.stderr[-2000:]
    return load_coords(out)


# ---------------------------------------------------------------------------------------------
# stage 1


def test_raw_sample_has_1110_trials_of_8_clicks():
    trials = raw_trials()
    assert len(trials) == 1110  # 222 distinct (reference, 8 stimuli) conditions, each shown 5 times
    assert len({(ref, tuple(sorted(c))) for ref, c in trials}) == 222
    assert all(len(clicks) == 8 for _, clicks in trials)


def test_stage1_writes_one_row_per_pairwise_judgment(stages):
    data = sio.loadmat(stages["detailed"], squeeze_me=True)
    responses = data["responses"]
    # each trial ranks 8 stimuli, which gives C(8, 2) = 28 pairwise judgments
    assert responses.shape == (1110 * 28, 5)
    assert names_of(data["responses_colnames"]) == ["trial", "ref", "s1", "s2", "N(D(ref, s1) > D(ref, s2))"]
    trial_numbers, rows_per_trial = np.unique(responses[:, 0], return_counts=True)
    assert len(trial_numbers) == 1110 and set(rows_per_trial) == {28}
    assert set(np.unique(responses[:, 4])) <= {0, 1}


def stage1_rows_from_raw_clicks(trials):
    """
    The rows stage 1 should write, computed from the raw clicks: (trial, ref, s1, s2, judgment).

    Stimuli are numbered from 1 in alphabetical order of their names. Each trial gives one row per
    pair of its 8 clicked stimuli, with s1 < s2. The judgment, N(D(ref, s1) > D(ref, s2)), is 1 when
    s2 was clicked before s1 (judged closer to the reference), and 0 otherwise.
    """
    names = sorted({ref for ref, _ in trials} | {s for _, clicks in trials for s in clicks})
    number = {name: i + 1 for i, name in enumerate(names)}
    rows = []
    for trial, (ref, clicks) in enumerate(trials, start=1):
        position = {stim: i for i, stim in enumerate(clicks)}
        for a, b in itertools.combinations(clicks, 2):
            s1, s2 = sorted((a, b), key=number.get)
            rows.append((trial, number[ref], number[s1], number[s2], int(position[s2] < position[s1])))
    return rows


def test_stage1_rows_equal_the_raw_clicks_row_by_row(stages):
    responses = sio.loadmat(stages["detailed"], squeeze_me=True)["responses"].astype(int)
    written = sorted(map(tuple, responses.tolist()))
    assert written == sorted(stage1_rows_from_raw_clicks(raw_trials()))


def test_stage1_first_row_is_the_documented_one(stages):
    # docs/rs-py-demo1.md: trial 1, reference giraffe (16), s1 bear (3), s2 elephant (13), judgment 1:
    # elephant was clicked before bear, so bear was judged farther from the giraffe
    data = sio.loadmat(stages["detailed"], squeeze_me=True)
    assert data["responses"][0].astype(int).tolist() == [1, 16, 3, 13, 1]
    names = names_of(data["stim_list"])
    assert (names[15], names[2], names[12]) == ("giraffe", "bear", "elephant")


def test_stage1_metadata_describes_the_dataset(stages):
    metadata = sio.loadmat(stages["detailed"], squeeze_me=True)["metadata"]
    values = {field: str(metadata[field]) for field in metadata.dtype.names}
    # stage 1 counts the sessions, trials and judgments itself; the other fields come from the parameters
    assert values == {"exp_name": "image", "subject": "S4", "num_sessions": "10", "num_trials": "1110",
                      "total_judgments": "31080", "judgment_type": "triadic"}


def test_stage1_lists_the_37_stimuli_of_the_raw_data(stages):
    data = sio.loadmat(stages["detailed"], squeeze_me=True)
    raw_names = {ref for ref, _ in raw_trials()} | {s for _, clicks in raw_trials() for s in clicks}
    names = names_of(data["stim_list"])
    assert len(names) == 37 and set(names) == raw_names


# ---------------------------------------------------------------------------------------------
# stage 2


def test_stage2_has_one_row_per_triad_with_all_repeats(stages):
    data = sio.loadmat(stages["combined"], squeeze_me=True)
    assert names_of(data["responses_colnames"]) == TRIADIC_COLNAMES
    responses = data["responses"]
    assert responses.shape == (5994, 5)  # distinct (reference, unordered pair) in the raw data
    assert responses[:, 4].sum() == 1110 * 28  # every judgment is counted once
    assert np.all(responses[:, 3] <= responses[:, 4])


def test_stage2_counts_equal_the_raw_clicks_triad_by_triad(stages):
    # N(D(ref, s1) > D(ref, s2)) counts the trials in which s2 was clicked before s1,
    # that is, judged closer to the reference
    farther, repeats = triads_from_raw_clicks(raw_trials())
    combined = combined_by_names(stages["combined"])
    assert len(combined) == 5994
    mismatches = [k for k, v in combined.items() if v != (farther[k], repeats[k])]
    assert mismatches == []


def test_stage2_equals_the_older_sample_file(stages):
    assert combined_by_names(stages["combined"]) == combined_by_names(SAMPLE_COMBINED)


# ---------------------------------------------------------------------------------------------
# stage 3 (on the committed sample of stage 2, which stage 3 can read)


def test_stage3_best_and_random_models_match_the_older_analysis(sample_fit):
    assert float(sample_fit["bestModelLL"]) == pytest.approx(BEST_MODEL_LL_S4, rel=0, abs=1e-12)
    assert float(sample_fit["randModelLL"]) == pytest.approx(RANDOM_MODEL_LL, rel=0, abs=1e-12)


def test_stage3_log_likelihoods_lie_between_random_and_best(sample_fit):
    raw = np.atleast_1d(sample_fit["rawLLs"])
    assert raw.shape == (2,)
    assert np.all(raw < 0)
    assert np.all(raw > RANDOM_MODEL_LL) and np.all(raw < BEST_MODEL_LL_S4)


def test_stage3_debiased_relative_ll_is_raw_plus_bias_minus_best(sample_fit):
    raw = np.atleast_1d(sample_fit["rawLLs"])
    bias = np.atleast_1d(sample_fit["biasEstimate"])
    debiased = np.atleast_1d(sample_fit["debiasedRelativeLL"])
    np.testing.assert_allclose(debiased, raw + bias - float(sample_fit["bestModelLL"]), rtol=0, atol=1e-12)


def test_stage3_writes_coordinates_for_each_dimension(sample_fit):
    assert np.atleast_2d(sample_fit["dim1"]).reshape(37, -1).shape == (37, 1)
    assert np.asarray(sample_fit["dim2"]).shape == (37, 2)
    assert names_of(sample_fit["stim_labels"]) == names_of(sio.loadmat(SAMPLE_COMBINED, squeeze_me=True)["metadata"]["stim_list"].item())


def test_stage3_is_reproducible_with_the_same_seed(sample_fit, tmp_path):
    result = run_fit(SAMPLE_COMBINED, tmp_path)
    assert result.returncode == 0, result.stderr[-2000:]
    again = load_coords(tmp_path)
    for key in ("dim1", "dim2", "rawLLs", "biasEstimate"):
        np.testing.assert_array_equal(np.asarray(again[key]), np.asarray(sample_fit[key]))


# The fit is deterministic on one machine (see the test above), but a 300-iteration fit is not
# converged, and other versions of numpy and scipy give slightly different results: the CI runner
# differed from the machine that wrote the fixture by up to 6e-5 (relative) in rawLLs. The
# tolerances below allow for that, and are still more than a thousand times smaller than the
# effect of an error in the formulas: for example, storing the total instead of the per-triad
# log-likelihood, or subtracting the best model's log-likelihood once per dimension instead of
# once, changes the stored values by 0.1 to 1000.
RTOL_ACROSS_MACHINES = 1e-3
# The bias estimate is the median of a random sample of 70 rows of the simulation tables, taken
# from the rows whose RMS:sigma ratio is near the fitted model's (utils/helpers.py,
# read_out_median_bias). The sample has a fixed seed, but which rows it draws depends on the order
# in which the 220 table files are listed, which depends on the file system (see the expected
# failure below), and on small differences in the RMS ratio. Between machines it differed by
# about 1%; this tolerance is that sampling error, with a margin.
ATOL_BIAS_ACROSS_MACHINES = 0.005


def test_stage3_matches_the_pinned_values(sample_fit):
    pinned = json.loads(FIXTURE.read_text())
    rtol = RTOL_ACROSS_MACHINES
    np.testing.assert_allclose(np.atleast_1d(sample_fit["rawLLs"]), pinned["rawLLs"], rtol=rtol)
    np.testing.assert_allclose(np.atleast_1d(sample_fit["biasEstimate"]), pinned["biasEstimate"], rtol=0,
                               atol=ATOL_BIAS_ACROSS_MACHINES)
    for dim in ("1", "2"):
        coords = np.atleast_2d(sample_fit[f"dim{dim}"]).reshape(37, -1)
        rms = float(np.sqrt(np.mean(pdist(coords) ** 2)))
        assert rms == pytest.approx(pinned["rms_distance"][dim], rel=rtol)
        if coords.shape[1] > 1:
            # the same configuration up to rotation, reflection, translation and scale
            _, _, disparity = procrustes(np.asarray(pinned["coordinates"][dim]), coords)
            assert disparity < 1e-4


# ---------------------------------------------------------------------------------------------
# known problems, marked as expected failures (strict: a fix makes the test pass, then remove the marker)


@pytest.mark.xfail(strict=True, reason="stage 2 writes stim_list at the top level, next to a metadata without it, "
                                      "and stage 3 reads stim_list from metadata whenever metadata exists")
def test_stage3_reads_the_output_of_stage2(stages, tmp_path):
    result = run_fit(stages["combined"], tmp_path)
    assert result.returncode == 0, result.stderr[-2000:]


@pytest.mark.xfail(strict=True, reason="a second fit in the same Python process hangs: each fit starts a "
                                      "multiprocessing manager and a logging listener thread before forking its workers")
def test_stage3_can_run_twice_in_one_process(tmp_path):
    try:
        result = run_fit(SAMPLE_COMBINED, tmp_path, "0", "--twice", timeout=30)
    except subprocess.TimeoutExpired:
        pytest.fail("the second fit in the same process did not finish within 30 seconds (one fit takes a few)")
    assert result.returncode == 0, result.stderr[-2000:]


@pytest.mark.xfail(strict=True, reason="stage 3 does not create its output folder (stages 1 and 2 do), "
                                      "so saving the fitted points fails")
def test_stage3_creates_its_output_folder(tmp_path):
    result = run_fit(SAMPLE_COMBINED, tmp_path / "not_yet_created")
    assert result.returncode == 0, result.stderr[-2000:]


@pytest.mark.xfail(strict=True, reason="the bias tables are read in the order the file system lists the 220 files "
                                      "(unsorted glob), so the random sample behind the bias estimate, and the "
                                      "estimate, differ between machines")
def test_bias_estimate_does_not_depend_on_the_order_of_the_table_files(monkeypatch):
    import glob as glob_module
    from repspaces.utils import helpers

    pinned = json.loads(FIXTURE.read_text())
    listing = glob_module.glob

    def bias_with_files_listed(order):
        monkeypatch.setattr(helpers.glob, "glob", lambda pattern: order(listing(pattern)))
        table = helpers.bias_dict()
        monkeypatch.setattr(helpers.glob, "glob", listing)
        return [helpers.read_out_median_bias(table, d, pinned["rms_distance"][str(d)], tolerance=0.5, samples=70)
                for d in (1, 2)]

    assert bias_with_files_listed(sorted) == bias_with_files_listed(lambda files: sorted(files, reverse=True))
