"""Check the release ZIP against the plugin folder without importing Qt."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parents[1]


def verify_package(root=ROOT):
    root = Path(root)
    folder = root / "echo-score"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("file_name") != "echo-score":
        raise ValueError("The plugin file_name must be echo-score")
    version = manifest.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a stable major.minor.patch plugin version")
    for field in ("tasks", "custom_tabs"):
        entries = manifest.get(field)
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"Missing plugin entry points: {field}")
        for module, class_name in entries:
            if (not all(part.isidentifier() for part in module.split("."))
                    or not class_name.isidentifier()):
                raise ValueError(f"Invalid plugin entry point: {module}.{class_name}")
            if not (folder / Path(*module.split("."))).with_suffix(".py").is_file():
                raise ValueError(f"Missing plugin entry module: {module}")
    files = {path.relative_to(folder).as_posix(): path.read_bytes()
             for path in folder.rglob("*") if path.is_file()
             and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}}
    expected = {f"echo-score/{name}": data for name, data in files.items()}
    archive = root / "echo-score.zip"
    with zipfile.ZipFile(archive) as bundle:
        if len(bundle.namelist()) != len(expected) or set(bundle.namelist()) != set(expected):
            raise ValueError("ZIP must contain exactly the plugin files under echo-score/")
        for name, content in expected.items():
            if bundle.read(name) != content:
                raise ValueError(f"ZIP content differs from the plugin folder: {name}")
    return {"version": version, "tag": f"v{version}",
            "zip_sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    result = verify_package()
    print(json.dumps(result, indent=2))
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as output:
            for key, value in result.items():
                output.write(f"{key}={value}\n")


if __name__ == "__main__":
    main()
