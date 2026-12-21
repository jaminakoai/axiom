"""Run identical integer edge cases on the two native backends."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

CLI = Path(__file__).resolve().parents[1] / "bin" / "axiom"


@pytest.mark.parametrize("backend", ["c", "llvm"])
def test_checked_integer_boundaries(backend, tmp_path):
    if backend == "llvm" and not shutil.which("clang"):
        pytest.skip("LLVM requires clang")
    source = tmp_path / "limits.ax"
    binary = tmp_path / "limits"
    source.write_text("""
    fn main() -> int {
        let n = rt_cli_args_count()
        let hi = 9223372036854775807
        let lo = -hi - 1
        if n == 2 { print(hi + 1) }
        if n == 3 { print(lo - 1) }
        if n == 4 { print(hi * 2) }
        if n == 5 { print(-lo) }
        if n == 6 { print(lo / -1) }
        if n == 7 { print(lo % -1) }
        if n == 8 { print(hi / (rt_cli_args_count() - 8)) }
        if n == 9 { print(hi % (rt_cli_args_count() - 9)) }
        print(lo / 1, hi % 2, lo % 3)
        return 0
    }
    """)
    subprocess.run([sys.executable, CLI, "build", source, "--backend", backend,
                    "-o", binary], check=True)
    normal = subprocess.run([binary], capture_output=True, text=True, check=True)
    assert normal.stdout.split() == ["-9223372036854775808", "1", "-2"]
    for n in range(2, 10):
        failed = subprocess.run([binary, *(["x"] * (n - 1))], capture_output=True, text=True)
        assert failed.returncode == 101, (n, failed)
        kind = "ARITHMETIC_OVERFLOW" if n < 8 else "ARITHMETIC_ZERO_DIV"
        assert kind in failed.stderr, (n, failed.stderr)
