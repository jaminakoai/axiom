#!/usr/bin/env bash
# Exercise the installed wheel without source checkout or editable imports.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
unset PYTHONPATH
cd "$work"
python -m pip wheel --no-deps --wheel-dir . "$root"
python -m venv env
env/bin/python -m pip install ./axiom_lang-*.whl
env/bin/python - "$root" <<'PY'
from pathlib import Path
import sys
import axiom
from axiom.resolver import STD_DIR

root = Path(sys.argv[1])
package = Path(axiom.__file__).parent
assert package.is_relative_to(sys.prefix), package
for src in (root / "std").rglob("*.ax"):
    installed = STD_DIR / src.relative_to(root / "std")
    assert installed.read_bytes() == src.read_bytes(), src
for header in (root / "axiom").glob("*.h"):
    assert (package / header.name).read_bytes() == header.read_bytes(), header
PY
printf '%s\n' 'import "std:time:date"' 'fn main() -> int { return 0 }' > module.ax
env/bin/axiom check module.ax
cp "$root/examples/01_hello.ax" hello.ax
for backend in c llvm; do
    env/bin/axiom build hello.ax --backend "$backend" -o "hello-$backend"
    "./hello-$backend" | grep -Fx '55'
done
