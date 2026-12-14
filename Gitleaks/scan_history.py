"""Run a redacted Git-history scan with a trusted installed Gitleaks CLI."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def scan_command(executable, help_text, repository):
    commands = set()
    in_commands = False
    for line in help_text.splitlines():
        if line.strip() == "Available Commands:":
            in_commands = True
            continue
        if in_commands and line and not line[0].isspace():
            break
        if in_commands:
            match = re.match(r"^\s+([a-z][a-z0-9-]*)\s{2,}\S", line)
            if match:
                commands.add(match.group(1))
    common = ["--redact", "--no-banner", "--log-opts=--all", "--exit-code=1"]
    if "git" in commands:
        return [executable, "git", *common, "--", str(repository)]
    if "detect" in commands:
        return [executable, "detect", *common, "--source", str(repository)]
    raise ValueError("No supported Gitleaks Git-history command advertised")


def verify_checkout(repository, env):
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=repository, env=env,
        capture_output=True, text=True, timeout=15, check=True,
    )
    if Path(result.stdout.rstrip("\n")).resolve() != repository:
        raise ValueError("Git checkout root does not match requested repository")


def scan(repository):
    repository = Path(repository).resolve(strict=True)
    if not repository.is_dir() or not (repository / ".git").exists():
        raise ValueError("Supply the root of a trusted local Git working tree")
    executable = shutil.which("gitleaks")
    if not executable:
        raise ValueError("Gitleaks is not installed on PATH")
    # Repository selection must come from the explicit argument, not an
    # inherited Git execution context. Keep Gitleaks policy configuration.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_")}
    env.update(NO_COLOR="1", LC_ALL="C")
    verify_checkout(repository, env)
    help_result = subprocess.run([executable, "--help"], cwd=repository,
                                 env=env, capture_output=True, text=True,
                                 timeout=15, check=True)
    command = scan_command(executable, help_result.stdout, repository)
    # A nonzero scan exit is final: never retry using an alternate command.
    return subprocess.run(command, cwd=repository, env=env,
                          timeout=600, check=False).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, help="trusted local Git checkout root")
    args = parser.parse_args()
    try:
        result = scan(args.repository)
        return result if result >= 0 else 1
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Gitleaks compatibility scan failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
