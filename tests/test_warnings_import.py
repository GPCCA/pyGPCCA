# This file is part of pyGPCCA.
#
# Copyright (c) 2020 Bernhard Reuter.
#
# pyGPCCA is free software: you can redistribute it and/or modify it under the terms of the GNU Lesser
# General Public License as published by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.
# ---------------------------------------------------------------------------------------------------------------------

"""Regression tests for warning imports when Python runs with ``-W``."""

import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("module", ["pygpcca._gpcca", "pygpcca._sorted_schur"])
def test_warnings_available_with_warnoptions(module: str) -> None:
    """``warnings`` must be bound even when ``sys.warnoptions`` is non-empty."""
    code = textwrap.dedent(
        f"""
        import warnings
        import {module} as m

        assert "warnings" in vars(m), "warnings was not imported"
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            m.warnings.warn("sentinel", UserWarning)
        assert len(caught) == 1
        assert str(caught[0].message) == "sentinel"
        """
    )
    result = subprocess.run(
        [sys.executable, "-W", "default", "-c", code],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
