import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile


def test_wheel_contains_runtime_resources(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [
            sys.executable,
            "-m",
            "build",
            "--wheel",
            "--outdir",
            str(tmp_path),
        ],
        cwd=project_root,
        check=True,
        capture_output=True,
        text=True,
    )

    wheels = list(tmp_path.glob("*.whl"))
    assert len(wheels) == 1
    required_resources = {
        "resources/settings/default.json",
        "resources/themes/default.json",
        "resources/icons/logo.svg",
        "resources/fonts/NotoSerifJP-Regular.otf",
        "resources/images/image.png",
    }
    with ZipFile(wheels[0]) as wheel:
        assert required_resources <= set(wheel.namelist())
