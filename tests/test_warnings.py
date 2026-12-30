import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("module", ["pygpcca._gpcca", "pygpcca._sorted_schur"])
@pytest.mark.parametrize("trigger", ["-W", "PYTHONWARNINGS"])
def test_warnings_imported_when_warnoptions_set(module: str, trigger: str):
    """`warnings` must be available even when Python starts with -W or PYTHONWARNINGS."""
    env = os.environ.copy()
    args = [sys.executable]
    if trigger == "-W":
        env.pop("PYTHONWARNINGS", None)
        args += ["-W", "default"]
    else:
        env["PYTHONWARNINGS"] = "default"

    code = f"""
import sys
import {module} as m
assert sys.warnoptions
assert 'warnings' in vars(m), 'warnings must be imported unconditionally'
m.warnings.warn('regression check', UserWarning)
"""
    proc = subprocess.run(args + ["-c", code], env=env, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr


def test_default_userwarning_filter_preserved():
    """Without warnoptions, the UserWarning filter and subprocess env are still configured."""
    env = os.environ.copy()
    env.pop("PYTHONWARNINGS", None)
    code = """
import os
import sys
import warnings
assert not sys.warnoptions
import pygpcca._gpcca
assert os.environ.get("PYTHONWARNINGS") == "always::UserWarning"
assert any(
    f[0] == "always" and f[2] is UserWarning
    for f in warnings.filters
)
"""
    proc = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
