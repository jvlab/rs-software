# -*- coding: utf-8 -*-
"""
Unit tests for function_registry, written as plain functions.
"""

from create_function_md_files import EXCLUDE_STEMS
from function_registry import SKIP_STEMS, build


def test_build_registers_functions_and_skips_private_defaults(tmp_path):
    src = tmp_path / "matlab"
    src.mkdir()
    (src / "rs_geofit.m").write_text("function rs_geofit()\n")
    (src / "Contents.m").write_text("% rs: contents\n")
    (src / "rs_aux_defaults_define_pvt.m").write_text("% private defaults\n")

    assert build([src]) == {"rs_geofit": "rs_geofit"}


def test_registry_skips_every_stem_that_gets_no_page():
    # A registered name with no page would become a broken link.
    assert set(EXCLUDE_STEMS) <= set(SKIP_STEMS)
