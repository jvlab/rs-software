"""
Characterization tests of the entry points (scripts/*.py, run) and of the readers of choice files.

The run(params) entry points are documented (docs/rs-py-scripts.md, CLAUDE.md) as accepting
a dict or a JSON string; MATLAB calls them through py.importlib. The dict form is exercised by
test_characterization_pipeline.py; the JSON form is tested here.

A choice file keeps its stimulus names in `stim_list`. The older analysis code stored it inside
`metadata`; the current stage 1 and stage 2 writers store it at the top level, next to a
`metadata` that no longer contains it. These tests record which reader accepts which layout.
"""

import contextlib
import io
import json
from pathlib import Path

import numpy as np
import pytest
import scipy.io as sio

from repspaces.scripts import model_fitting, write_choice_file, write_choice_file_detailed
from repspaces.utils.util import read_combined_choices

SAMPLES = Path(__file__).resolve().parents[1] / "examples" / "samples"
SAMPLE_COMBINED = SAMPLES / "choice_files" / "image_choices_S4.mat"
SAMPLE_DETAILED = SAMPLES / "choice_files" / "image_detailed_choices_S4.mat"
METADATA = {"exp_name": "image", "subject": "S4", "judgment_type": "triadic"}
TRIADIC_COLNAMES = ["ref", "s1", "s2", "N(D(ref, s1) > D(ref, s2))", "N_Repeats(D(ref, s1) > D(ref, s2))"]


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args)


# ---------------------------------------------------------------------------------------------
# run(params) with a JSON string


@pytest.mark.parametrize("script", [
    pytest.param(write_choice_file_detailed, id="stage 1"),
    pytest.param(write_choice_file, id="stage 2"),
    pytest.param(model_fitting, id="stage 3"),
])
@pytest.mark.xfail(strict=True, raises=(AttributeError, ValueError),
                   reason="run(params) is documented to accept a JSON string, but it treats params as a dict")
def test_run_accepts_a_json_string(script, tmp_path):
    params = {"input_path": str(tmp_path / "missing"), "output_dir": str(tmp_path / "out"),
              "filepath": str(tmp_path / "missing.mat"), "metadata": dict(METADATA)}
    # with a dict, these parameters fail because the input does not exist; with a JSON string they
    # must fail the same way, not because the string is not a dict
    with pytest.raises((FileNotFoundError, OSError)):
        quiet(script.run, json.dumps(params))


# ---------------------------------------------------------------------------------------------
# the reader of stage 3 (utils.util.read_combined_choices), on the three layouts


def write_combined(path, *, names_in_metadata, names_at_top_level):
    """
    A small triadic combined choice file with 3 stimuli and one triad. The names are a character
    array, as MATLAB and the older analysis code write them. (The reader extracts the names inside
    metadata from the printed form of that array, so other array types would not read back.)
    """
    names = np.array(["ant", "bee", "cat"])
    metadata = {"exp_name": "x", "subject": "y"}
    if names_in_metadata:
        metadata["stim_list"] = names
    variables = {"responses": np.array([[1.0, 2.0, 3.0, 2.0, 5.0]]), "responses_colnames": TRIADIC_COLNAMES,
                 "metadata": metadata}
    if names_at_top_level:
        variables["stim_list"] = names
    if not names_in_metadata and not names_at_top_level:
        raise ValueError("the stimulus names must be somewhere")
    sio.savemat(path, variables)
    return str(path)


def test_stage3_reader_on_the_committed_sample():
    responses, repeats, _, stim_list = read_combined_choices(str(SAMPLE_COMBINED))
    assert len(stim_list) == 37
    assert len(responses) == 5994 and sum(repeats.values()) == 31080


def test_stage3_reader_with_names_inside_metadata(tmp_path):
    _, _, _, stim_list = read_combined_choices(
        write_combined(tmp_path / "c.mat", names_in_metadata=True, names_at_top_level=False))
    assert [s.strip() for s in stim_list] == ["ant", "bee", "cat"]


def test_stage3_reader_counts_and_repeats(tmp_path):
    responses, repeats, _, _ = read_combined_choices(
        write_combined(tmp_path / "c.mat", names_in_metadata=True, names_at_top_level=False))
    # row ref=1, s1=2, s2=3: key ((ref, s1), (ref, s2)) with 0-based numbers
    assert responses == {((0, 1), (0, 2)): 2}
    assert repeats == {((0, 1), (0, 2)): 5}


def test_stage3_reader_with_names_at_top_level_next_to_metadata(tmp_path):
    _, _, _, stim_list = read_combined_choices(
        write_combined(tmp_path / "c.mat", names_in_metadata=False, names_at_top_level=True))
    assert [s.strip() for s in stim_list] == ["ant", "bee", "cat"]


def test_stage3_reader_prefers_the_names_at_top_level(tmp_path):
    path = tmp_path / "c.mat"
    sio.savemat(path, {"responses": np.array([[1.0, 2.0, 3.0, 2.0, 5.0]]), "responses_colnames": TRIADIC_COLNAMES,
                       "metadata": {"stim_list": np.array(["old1", "old2", "old3"])},
                       "stim_list": np.array(["ant", "bee", "cat"])})
    assert read_combined_choices(str(path))[3] == ["ant", "bee", "cat"]


@pytest.mark.parametrize("as_cell_array", [False, True])
def test_stage3_reader_strips_padding_and_needs_no_metadata(as_cell_array, tmp_path):
    # names of different lengths are padded with blanks in a character array, not in a cell array
    names = np.array(["ant", "dolphin", "cat"], dtype=object if as_cell_array else None)
    path = tmp_path / "c.mat"
    sio.savemat(path, {"responses": np.array([[1.0, 2.0, 3.0, 2.0, 5.0]]), "responses_colnames": TRIADIC_COLNAMES,
                       "stim_list": names})
    assert read_combined_choices(str(path))[3] == ["ant", "dolphin", "cat"]


@pytest.mark.parametrize("extra", [{}, {"metadata": {"subject": "y"}}])
def test_stage3_reader_explains_missing_names(extra, tmp_path):
    path = tmp_path / "c.mat"
    sio.savemat(path, {"responses": np.array([[1.0, 2.0, 3.0, 2.0, 5.0]]), "responses_colnames": TRIADIC_COLNAMES,
                       **extra})
    with pytest.raises(ValueError, match="no stimulus names"):
        read_combined_choices(str(path))


# ---------------------------------------------------------------------------------------------
# the reader of stage 2, on the committed detailed sample (older layout)


def test_stage2_reads_the_committed_detailed_sample(tmp_path):
    quiet(write_choice_file.run, {"input_path": str(SAMPLE_DETAILED), "output_dir": str(tmp_path),
                                  "metadata": dict(METADATA)})
    assert (tmp_path / "image_choices_S4.mat").exists()
