"""Offline registry and patch integrity validation, not source or license qualification."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def patch_inventory(directory):
    base = directory / "patches"
    if not base.exists() and not base.is_symlink():
        return set()
    require(base.is_dir() and not base.is_symlink(), "invalid patches directory")
    found = set()

    def walk_error(error):
        raise error

    for parent, directories, files in os.walk(base, followlinks=False, onerror=walk_error):
        for name in directories + files:
            require(not (Path(parent) / name).is_symlink(), "symlink forbidden in patches")
        for name in files:
            path = Path(parent) / name
            require(path.is_file(), "nonregular file in patches")
            if path.suffix == ".patch":
                found.add(path.relative_to(directory.parent).as_posix())
    return found


def load_projects(root):
    root = Path(root).resolve()
    registry = root / "registry" / "projects.json"
    require(registry.parent.is_dir() and not registry.parent.is_symlink(), "invalid registry directory")
    require(registry.is_file() and not registry.is_symlink(), "invalid registry file")
    data = json.loads(registry.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    require(isinstance(data, dict) and set(data) == {"schema", "projects"}, "unexpected registry fields")
    require(type(data["schema"]) is int and data["schema"] == 1, "unsupported schema")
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
        require(isinstance(url, str) and re.fullmatch(r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", url), "invalid upstream URL")
        require(url.rsplit("/", 1)[-1] not in {".", ".."}, "invalid upstream repository")
        patches = project["patches"]
        require(isinstance(patches, list), "invalid patch list")
        inventory = patch_inventory(directory)
        if project["status"] == "candidate":
            require(not patches and all(project[k] is None for k in ("version","commit","license_review")), "candidate cannot have admitted source or patches")
            require(not inventory, "candidate cannot contain patch files")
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
            with target.open("rb") as stream:
                require(hashlib.file_digest(stream, "sha256").hexdigest() == patch["sha256"], "patch digest mismatch")
        require(seen == inventory, "patch inventory mismatch")
    return projects


def validate(root):
    return len(load_projects(root))

if __name__ == "__main__":
    try:
        count = validate(Path(__file__).resolve().parents[1])
        print(f"Validated {count} project records (metadata and integrity only)")
    except (OSError, ValueError, TypeError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        sys.exit(1)
