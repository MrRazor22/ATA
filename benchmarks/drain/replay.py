"""Apply the recorded patches to pinned Drain and replay both stages."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
UPSTREAM_COMMIT = "d9d4180784cde9afef990eeeb458591011933f9b"


def patch_metrics(patch):
    files = added = deleted = 0
    for line in patch.read_text(encoding="utf-8").splitlines():
        if line.startswith("--- "):
            files += 1
        elif line.startswith("+") and not line.startswith("+++ "):
            added += 1
        elif line.startswith("-") and not line.startswith("--- "):
            deleted += 1
    return f"{files} files, +{added}/-{deleted}, {added + deleted} churn"


def verify_patch(upstream, project, phase, patch, label):
    if patch.stat().st_size:
        subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=project, check=True)
    result = subprocess.run(
        [sys.executable, "-B", "-W", "ignore::SyntaxWarning", str(ROOT / "verify.py"),
         str(upstream), str(project), str(phase)],
        capture_output=True, text=True,
    )
    passed = re.search(r"\d+/\d+ groups passed", result.stdout)
    print(f"{label} | {patch_metrics(patch)} | {passed.group() if passed else 'FAIL'}", flush=True)
    return result


def replay(upstream, submission, show_first_attempts):
    with TemporaryDirectory(prefix="drain-replay-") as work:
        project = Path(work)
        original = upstream / "logparser/Drain/Drain.py"
        (project / "Drain.py").write_text(original.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        succeeded = True
        for phase, filename in enumerate(("architecture.patch", "feature.patch"), 1):
            label = f"{submission.name} stage {phase}"
            first = submission / f"first-{filename}"
            if show_first_attempts and first.is_file():
                with TemporaryDirectory(prefix="drain-first-") as attempt:
                    shutil.copytree(project, attempt, dirs_exist_ok=True)
                    verify_patch(upstream, Path(attempt), phase, first, f"{label} first attempt")
            result = verify_patch(upstream, project, phase, submission / filename, label)
            if result.returncode:
                print(result.stderr.strip())
                succeeded = False
        return succeeded


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="Clean checkout of LogPAI Logparser")
    parser.add_argument("--first-attempts", action="store_true", help="Replay saved attempts before corrections")
    args = parser.parse_args()
    upstream = args.upstream.resolve()
    head = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True).strip()
    if head != UPSTREAM_COMMIT:
        parser.error(f"checkout upstream {UPSTREAM_COMMIT} before replay")
    clean = subprocess.run(
        ["git", "-C", str(upstream), "diff", "--quiet", "HEAD", "--", "logparser/Drain/Drain.py",
         "data/loghub_2k/HDFS/HDFS_2k.log", "data/test_log/unknow.log"],
    )
    if clean.returncode:
        parser.error("upstream parser and datasets must match the pinned commit")
    outcomes = [
        replay(upstream, submission, args.first_attempts)
        for submission in sorted((ROOT / "results").iterdir())
    ]
    sys.exit(0 if all(outcomes) else 1)
