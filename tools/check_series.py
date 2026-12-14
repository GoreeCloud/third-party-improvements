"""Check an ordered patch series against an explicitly supplied local Git source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

if __package__:
    from .validate import load_projects, require
else:
    from validate import load_projects, require

MAX_PATCH_BYTES = 16 * 1024 * 1024


def git(directory, env, args, data=None):
    result = subprocess.run(
        ["git", "-C", str(directory), *args], input=data,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
        timeout=60, check=False,
    )
    if result.returncode:
        raise ValueError(f"Git operation {args[0]} failed (exit {result.returncode})")
    return result.stdout.decode("utf-8").strip()


def check_series(root, name, source):
    root = Path(root).resolve()
    projects = load_projects(root)
    selected = next((p for p in projects if p["name"] == name), None)
    require(selected is not None, "unknown project")
    require(selected["status"] == "admitted", "project must be admitted")
    require(selected["patches"], "no registered patches")
    source = Path(source).resolve(strict=True)
    require(source.is_dir(), "source must be a trusted local Git directory")
    with tempfile.TemporaryDirectory(prefix="gc-patch-check-") as temporary:
        scratch = Path(temporary)
        env = {
            "PATH": os.defpath, "HOME": temporary, "XDG_CONFIG_HOME": temporary,
            "LANG": "C", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
            "GIT_ALLOW_PROTOCOL": "file",
        }
        git(scratch, env, ["init", "--quiet", "--template="])
        pin = selected["commit"]
        git(scratch, env, ["fetch", "--quiet", "--depth=1", "--no-tags",
                           "--no-recurse-submodules", "--", source.as_uri(), pin])
        actual = git(scratch, env, ["rev-parse", "--verify", "FETCH_HEAD^{commit}"])
        require(actual == pin, "source revision mismatch")
        git(scratch, env, ["read-tree", pin])
        for item in selected["patches"]:
            target = root / item["path"]
            with target.open("rb") as stream:
                patch = stream.read(MAX_PATCH_BYTES + 1)
            require(0 < len(patch) <= MAX_PATCH_BYTES, "patch exceeds size limit or is empty")
            require(hashlib.sha256(patch).hexdigest() == item["sha256"], "patch digest mismatch")
            git(scratch, env, ["apply", "--cached", "--whitespace=error", "-"], patch)
        tree = git(scratch, env, ["write-tree"])
        return {"project": name, "base_commit": pin, "result_tree": tree,
                "patch_count": len(selected["patches"]),
                "scope": "local patch applicability only"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="exact admitted project name")
    parser.add_argument("--source", required=True, type=Path,
                        help="trusted local upstream Git directory")
    args = parser.parse_args()
    try:
        print(json.dumps(check_series(Path(__file__).resolve().parents[1],
                                      args.project, args.source), sort_keys=True))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"Patch check failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
