"""Recheck saved benchmark submissions and count their production source lines."""

from pathlib import Path
import subprocess
import sys


root = Path(__file__).resolve().parent
shipments = root / "shipments"
agent_loop = root / "agent-loop"
holdout = root / "holdout"


def run(project, verifier, *options):
    output = subprocess.run(
        [sys.executable, "-B", str(verifier), str(project), *options],
        capture_output=True,
        text=True,
    )
    summary = [line for line in output.stderr.splitlines() if line.startswith(("Ran ", "FAILED", "OK"))]
    if not summary:
        return output.stderr.strip() or output.stdout.strip()
    return " / ".join(summary)


def source_lines(project):
    return sum(
        bool(line.strip()) and not line.lstrip().startswith("#")
        for file in project.glob("*.py")
        for line in file.read_text(encoding="utf-8").splitlines()
    )


if __name__ == "__main__":
    print("Workload | Submission | Source lines | Checks")
    for phase in (1, 2):
        for project in sorted((shipments / "results" / f"phase{phase}").iterdir()):
            checks = run(project, shipments / "verify.py", str(phase))
            if phase == 2:
                visibility = run(project, shipments / "verify.py", "2", "--visibility")
                checks += f" | visibility: {visibility}"
            print(f"Shipment phase {phase} | {project.name} | {source_lines(project)} | {checks}")
    starter = agent_loop / "starter"
    print(f"Tool loop | starter | {source_lines(starter)} | {run(starter, agent_loop / 'verify.py', '--legacy')}")
    for project in sorted((agent_loop / "results").iterdir()):
        checks = run(project, agent_loop / "verify.py")
        legacy = run(project, agent_loop / "verify.py", "--legacy")
        print(f"Tool loop | {project.name} | {source_lines(project)} | {checks} | legacy: {legacy}")
    for project in sorted((holdout / "results").iterdir()):
        checks = run(project, holdout / "verify.py")
        print(f"Holdout | {project.name} | {source_lines(project)} | {checks}")
