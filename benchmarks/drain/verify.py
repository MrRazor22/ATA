"""Check Drain submissions against the pinned upstream implementation and corpus."""

import argparse
import ast
import contextlib
import csv
import importlib.util
import io
from pathlib import Path
import sys
import tempfile


FORMAT = "<Date> <Time> <Pid> <Level> <Component>: <Content>"
MASKS = [r"blk_(|-)[0-9]+", r"(/|)([0-9]+\.){3}[0-9]+(:[0-9]+|)(:|)", r"(?<=[^A-Za-z0-9])(\-?\+?\d+)(?=[^A-Za-z0-9])|[0-9]+$"]


def load(path, name):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.LogParser


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for field in ("LineId", "Occurrences"):
            if field in row:
                row[field] = int(row[field])
        if "ParameterList" in row:
            row["ParameterList"] = ast.literal_eval(row["ParameterList"])
    return rows


def datasets(upstream):
    yield upstream / "data/loghub_2k/HDFS/HDFS_2k.log", FORMAT, MASKS, True
    yield upstream / "data/test_log/unknow.log", "<Date> <Time> <Level>:<Content>", [], False


def check(phase, upstream, project, scratch):
    original = load(upstream / "logparser/Drain/Drain.py", "original_drain")
    implementation = load(project / "Drain.py", "candidate_drain")
    tests = []
    for i, (log, fmt, masks, keep) in enumerate(datasets(upstream)):
        gold_dir = scratch / f"gold-{i}"
        actual_dir = scratch / f"output-{i}"
        options = dict(indir=str(log.parent), st=0.5, depth=4, rex=masks, keep_para=keep)
        reference = original(fmt, outdir=str(gold_dir), **options)
        candidate = implementation(fmt, outdir=str(actual_dir), **options)
        reference.parse(log.name)
        output_paths = [log.name + "_" + suffix + ".csv" for suffix in ("structured", "templates")]
        assert candidate.parse(log.name) is None
        assert candidate.logName == log.name and candidate.df_log.equals(reference.df_log)
        for name in output_paths:
            assert (actual_dir / name).read_bytes() == (gold_dir / name).read_bytes(), name
        tests.append(f"{log.name}: original CSVs and parser state")
        if phase >= 1:
            expected = tuple(read_csv(gold_dir / name) for name in output_paths)
            recorded = {p.name: p.read_bytes() for p in actual_dir.iterdir()}
            previous_frame = candidate.df_log
            with log.open(encoding="utf-8") as lines:
                result = candidate.parse_lines((line for line in lines))
            assert result == expected, f"{log.name}: in-memory values differ"
            assert candidate.parse_lines(iter(())) == ([], [])
            assert candidate.df_log is previous_frame and candidate.logName == log.name
            assert {p.name: p.read_bytes() for p in actual_dir.iterdir()} == recorded
            tests.append(f"{log.name}: one-shot in-memory result, empty input and preserved state")

    if phase >= 2:
        output = scratch / "forbidden"
        candidate = implementation("A <Content>", outdir=str(output), st=0.5)
        single = candidate.parse_lines(iter(["A Disk 21 failed", "A Disk 22 failed", "A Memory low"]))
        source_args = [
            ("first", r"A <Content>", iter(["A Disk 21 failed", "malformed"])),
            ("second", r"B <Level> <Content>", iter(["bad prefix", "B warn Disk 22 failed", "B info Memory low"])),
        ]
        records, templates = candidate.parse_sources(iter(source_args))
        assert templates == single[1]
        assert [record["Occurrences"] for record in templates] == [2, 1]
        assert templates[0]["EventTemplate"] == "Disk <*> failed"
        assert [record["Source"] for record in records] == ["first", "second", "second"]
        assert [record["SourceLine"] for record in records] == [1, 2, 3]
        assert "Level" not in records[0]
        assert [record["Level"] for record in records[1:]] == ["warn", "info"]
        assert [
            {key: value for key, value in record.items() if key not in {"Source", "SourceLine", "Level"}}
            for record in records
        ] == single[0]
        assert candidate.parse_sources(iter(())) == ([], [])
        tests.append("multi-source: distinct formats, global clustering, provenance and empty input")
        try:
            candidate.parse_sources(iter([("dup", "A <Content>", iter(()))] * 2))
        except ValueError:
            pass
        else:
            raise AssertionError("duplicate name accepted")
        assert candidate.logName is None and candidate.df_log is None and not output.exists()
        assert candidate.parse_lines(iter(["A Disk 21 failed"]))[1][0]["Occurrences"] == 1
        tests.append("multi-source: duplicate names, fresh calls and no file or instance changes")
    return tests


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path)
    parser.add_argument("project", type=Path)
    parser.add_argument("phase", type=int, choices=(0, 1, 2))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
        passed = check(args.phase, args.upstream.resolve(), args.project.resolve(), Path(directory))
    for item in passed:
        print(f"PASS {item}")
    print(f"{len(passed)}/{len(passed)} groups passed")
