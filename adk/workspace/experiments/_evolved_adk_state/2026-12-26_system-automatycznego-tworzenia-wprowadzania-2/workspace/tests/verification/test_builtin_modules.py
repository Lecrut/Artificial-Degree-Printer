"""A module of `tools/verification` missing from the list ran as a promoted validator on every file of the project and
failed it with `No module named 'adk.core'` (§LXXXI)."""

from __future__ import annotations

from pathlib import Path

from adk.tools.verification import test_runner


def test_every_module_of_the_package_is_listed_as_built_in() -> None:
    assert {p.name for p in Path(test_runner.__file__).parent.glob("*.py")} <= test_runner.BUILTIN_VERIFICATION_MODULES
