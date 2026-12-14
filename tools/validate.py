"""Offline registry and patch integrity validation, not source or license qualification."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

def require(condition, message):
    if not condition:
        raise ValueError(message)

def validate(root):
    root = Path(root).resolve()
    registry = root / "registry" / "projects.json"
    require(not registry.is_symlink(), "registry must not be a symlink")
    data = json.loads(registry.read_text(encoding="utf-8"))
    require(isinstance(data, dict) and data.get("schema") == 1, "unsupported schema")
    projects = data.get("projects")
    require(isinstance(projects, list) and projects, "projects required")
    names = set()
    for project in projects:
        require(isinstance(project, dict), "invalid project")
        require(set(project) == {"name","upstream","status","version","commit","license_review","patches"}, "unexpected project fields")
        name = project["name"]
        require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name), "invalid name")
        require(name.casefold() not in names, "duplicate project")
        names.add(name.casefold())
        directory = root / name
        require(directory.is_dir() and not directory.is_symlink() and (directory / "README.md").is_file() and not (directory / "README.md").is_symlink(), "missing scope README")
        url = project["upstream"]
        require(isinstance(url, str) and re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", url), "invalid upstream URL")
        patches = project["patches"]
        require(isinstance(patches, list), "invalid patch list")
        if project["status"] == "candidate":
            require(not patches and all(project[k] is None for k in ("version","commit","license_review")), "candidate cannot have admitted source or patches")
            continue
        require(project["status"] == "admitted", "invalid status")
        require(isinstance(project["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", project["commit"]), "immutable commit required")
        for key in ("version", "license_review"):
            require(isinstance(project[key], str) and project[key].strip(), f"{key} required")
        seen = set()
        for patch in patches:
            require(isinstance(patch, dict) and set(patch) == {"path","sha256"}, "invalid patch entry")
            path = patch["path"]
            require(isinstance(path, str) and "\\" not in path, "invalid patch path")
            posix = PurePosixPath(path)
            require(len(posix.parts) >= 3 and posix.parts[:2] == (name,"patches") and ".." not in posix.parts and str(posix) == path and posix.suffix == ".patch", "patch outside scope")
            require(path not in seen, "duplicate patch")
            seen.add(path)
            target = root / path
            require(not any((root.joinpath(*posix.parts[:i])).is_symlink() for i in range(1,len(posix.parts)+1)), "symlink forbidden")
            require(target.is_file(), "missing patch")
            require(isinstance(patch["sha256"],str) and re.fullmatch(r"[0-9a-f]{64}",patch["sha256"]), "invalid SHA-256")
            require(hashlib.sha256(target.read_bytes()).hexdigest() == patch["sha256"], "patch digest mismatch")
    return len(projects)

if __name__ == "__main__":
    try:
        count = validate(Path(__file__).resolve().parents[1])
        print(f"Validated {count} project records (metadata and integrity only)")
    except (OSError, ValueError, TypeError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        sys.exit(1)
