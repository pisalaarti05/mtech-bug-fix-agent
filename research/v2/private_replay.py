"""Private Docker host with Linux containers only. Run from repo root with the original zip."""
import csv
from hashlib import sha256
import json
import os
import stat
import public_controls
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

from public_controls import HERE, CASES, build, controls, probe
from inventory import rows


def private_checkout(task, revision, folder):
    # Git for Windows marks packed objects read-only. Keep Git metadata
    # outside the disposable case tree so only source reaches the worker.
    from public_controls import run
    meta = folder.parent / (folder.name + "-git")
    run("git", "init", "-q", "--separate-git-dir", str(meta), str(folder))
    run("git", "-C", str(folder), "fetch", "-q", "--depth=1",
        "https://github.com/" + task["repo"] + ".git", revision)
    run("git", "-C", str(folder), "checkout", "-q", "--detach", revision)
    (folder / ".git").unlink()
    for path in folder.rglob("*"):
        if path.is_symlink() or (path.is_file() and path.suffix == ".pyc"):
            path.unlink()
    for path in meta.rglob("*"):
        if path.is_file() and not path.is_symlink():
            path.chmod(stat.S_IREAD | stat.S_IWRITE)


def reconstruct(task, record, original, expected):
    source = original.decode().replace("\r\n", "\n")
    old = record["prompt"].split("\nBUGGY CODE TO REPLACE:\n", 1)[1].split(
        "\n\nReturn only the complete corrected replacement", 1)[0]
    code = record["model_response"]
    if not old or source.count(old) != 1 or not code.strip():
        raise ValueError("ambiguous target")
    if task["granularity"] == "file" and old != source:
        raise ValueError("partial file")
    if sha256(code.encode()).hexdigest() != expected["extracted_sha256"]:
        raise ValueError("wrong response")
    result = source.replace(old, code, 1).encode()
    if sha256(result).hexdigest() != expected["applied_sha256"]:
        raise ValueError("unexpected substitution")
    return result


def replay(task, pair, archive, root):
    eligible = controls(task, root, pair)
    if task["fingerprint"] == CASES[1]:
        return  # Controls already repeat the two digest-identical candidates.
    for row in pair:
        fp, arm = row["fingerprint"], row["arm"]
        name, = [n for n in archive.namelist() if n.endswith(f"_{fp}_{arm}.json")]
        record = json.loads(archive.read(name))
        relative = row["path"]
        original = (root / "before" / relative).read_bytes()
        data = reconstruct(task, record, original, row)
        if data == original:
            print(fp, arm, "unchanged")
            continue
        outcomes = []
        for attempt in (1, 2):
            tree = root / (arm + str(attempt))
            shutil.copytree(root / "before", tree)
            (tree / relative).write_bytes(data)
            verdict = probe(tree, task, relative, task["fail_to_pass"].split("|"), tree.name)
            outcomes.append(verdict)
            if verdict != "pass":
                break
        print(fp, arm, outcomes, "eligible" if eligible else "diagnostic only", flush=True)


def main(path):
    if os.name == "nt":
        public_controls.checkout = private_checkout
    if sha256(Path(path).read_bytes()).hexdigest() != "311c794483f466a5558b1fc736a05dbf480143e2f20a0b8fcb5c62e9079e3cf7":
        raise ValueError("wrong archive")
    tasks = rows(HERE.parent / "protocol/goldset-evaluation-sample.csv")
    with (HERE / "replay.csv").open() as f:
        records = list(csv.DictReader(f))
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
    with zipfile.ZipFile(path) as archive:
        for fp in dict.fromkeys([*CASES, *(r["fingerprint"] for r in records)]):
            pair = [r for r in records if r["fingerprint"] == fp]
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    replay(tasks[fp], pair, archive, Path(tmp))
            except Exception as exc:
                print(fp, "unresolved", type(exc).__name__, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
