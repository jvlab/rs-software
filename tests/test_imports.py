"""
Every module of rs_py can be imported.

This catches modules that are broken before any of their functions is called, for example
after a file is moved or renamed. The modules that cannot be imported today are marked as
expected failures, with the reason; a fix makes the test pass and the marker must then be removed
(strict=True turns an unexpected pass into a failure).
"""

import importlib
import pkgutil

import pytest

import src.rs_py as rs_py

# Modules that cannot be imported today, with the reason. (The old curved-space comparison,
# which could not be imported, was moved to src/rs_py/deprecated/, which is not a package.)
CANNOT_BE_IMPORTED = {}


def all_modules():
    """Every module under src/rs_py, except the tests themselves (deprecated/ is not a package)."""
    names = [m.name for m in pkgutil.walk_packages(rs_py.__path__, "src.rs_py.")]
    return sorted(n for n in names if ".tests" not in n)


def module_param(name):
    if name in CANNOT_BE_IMPORTED:
        return pytest.param(name, marks=pytest.mark.xfail(strict=True, reason=CANNOT_BE_IMPORTED[name]))
    return name


def test_deprecated_code_is_not_imported():
    assert not any(".deprecated" in n for n in all_modules())


def test_the_package_has_modules():
    # guards against the list below silently becoming empty (for example after a move)
    assert len(all_modules()) >= 20


@pytest.mark.parametrize("name", [module_param(n) for n in all_modules()])
def test_module_can_be_imported(name):
    importlib.import_module(name)
