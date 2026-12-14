"""The layer contracts are live and provably enforceable."""
# P3c port: verbatim from maverick-mcp/tests/screening/test_layers.py
# (P3c prerequisite — no dedicated spec node; enforces the impl-map R6 layer
# contracts, which land in this task).
# Import adaptations per bawan/p3c-porting-contract.md §1; all other lines identical.

import shutil
import subprocess


def test_import_contracts_pass():
    exe = shutil.which("lint-imports")
    assert exe, "lint-imports not on PATH (dev group not installed?)"
    result = subprocess.run([exe], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 broken" in result.stdout
