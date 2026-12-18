"""Run the real timing logic from the applied patch without the UI dependencies."""
from pathlib import Path
import subprocess
import sys
import tempfile

source = Path(sys.argv[1]).read_text()
parts = [
    source[source.index("use std::time::Duration"):source.index("#[derive(Deserialize)]")],
    source[source.index("#[derive(Clone, Copy"):source.index('#[cfg(target_os = "linux")]')],
    source[source.index("#[cfg(test)]"):],
]
with tempfile.TemporaryDirectory() as directory:
    test = Path(directory) / "state.rs"
    test.write_text("\n".join(parts))
    binary = test.with_suffix("")
    subprocess.run(["rustc", "--edition=2024", "-Adead_code", "--test", test, "-o", binary], check=True)
    subprocess.run([binary], check=True)
