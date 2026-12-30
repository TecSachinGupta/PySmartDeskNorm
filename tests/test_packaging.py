import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile


def test_wheel_contains_runtime_resources(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    # Build from a clean copy: a stale build/lib in the repo would hide missing resources.
    project_root = tmp_path / "project"
    shutil.copytree(
        repo_root / "src",
        project_root / "src",
        ignore=shutil.ignore_patterns("*.egg-info", "__pycache__"),
    )
    for name in ("pyproject.toml", "README.md"):
        shutil.copy(repo_root / name, project_root)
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
