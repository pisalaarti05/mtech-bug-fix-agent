"""Public controls use digest-matched public bytes only. No private archive on CI."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
CASES = ("327ccfcf29deb3e4", "ef8289b71c6cbf6a")


def run(*args, **kwargs):
    return subprocess.run(args, check=True, timeout=120, **kwargs)


def checkout(task, revision, folder):
    run("git", "init", "-q", str(folder))
    run("git", "-C", str(folder), "fetch", "-q", "--depth=1",
        "https://github.com/" + task["repo"] + ".git", revision)
    run("git", "-C", str(folder), "checkout", "-q", "--detach", revision)
    shutil.rmtree(folder / ".git")
    # Remove links and cached bytecode from disposable trees before mounting.
    for path in folder.rglob("*"):
        if path.is_symlink() or (path.is_file() and path.suffix == ".pyc"):
            path.unlink()


def build(folder):
    shutil.copyfile(HERE / "probe.py", folder / "probe.py")
    (folder / "Dockerfile").write_text("""FROM python:3.13.18-slim
RUN python -m pip install --no-cache-dir pytest==8.4.2 typing-extensions==4.15.0
COPY probe.py /probe.py
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 HOME=/tmp
USER 65534:65534
WORKDIR /case
ENTRYPOINT ["python","-I","-B","/probe.py"]
""")
    run("docker", "build", "-q", "-t", "goldset-probe:local", str(folder))


def classify(e, module, relative, ids, digest):
    if e["disk"] != digest:
        return "wrong_disk"
    if "syntax" in e:
        return "syntax"
    path = "/case/" + relative
    if e["errors"] or sorted(e["collected"]) != sorted(ids):
        return "collection"
    if e["loads"] != [[module, path, digest]] or e["origin"] != path or not e["calls"]:
        return "unverified_import"
    for outcome, status, assertions in [("passed", 0, []), ("failed", 1, ids)]:
        expected = [[node, phase, outcome if phase == "call" else "passed"]
                    for node in ids for phase in ("setup", "call", "teardown")]
        if (sorted(e["reports"]) == sorted(expected) and e["exit"] == status
                and sorted(e["assertion"]) == sorted(assertions)):
            return "pass" if status == 0 else "assertion"
    if (module == "pathfinding.core.world" and e.get("attribute") == ["int", "cleanup"]
            and e.get("exception", [])[:2] == ["AttributeError", "cleanup"]
            and e["exit"] == 1 and sorted(e["reports"]) == sorted(expected)):
        return "diagnostic_attribute_error"
    return "unresolved"


def probe(tree, task, relative, ids, label):
    module = task["module"].removesuffix(".__init__")
    digest = sha256((tree / relative).read_bytes()).hexdigest()
    name = run("docker", "create", "--network=none", "--read-only", "--cap-drop=ALL",
               "--security-opt=no-new-privileges", "--memory=768m", "--cpus=1",
               "--pids-limit=48", "--tmpfs=/tmp:rw,noexec,nosuid,size=64m",
               "--mount", f"type=bind,src={tree},dst=/case,readonly", "goldset-probe:local", module, relative, *ids,
               stdout=subprocess.PIPE, text=True).stdout.strip()
    try:
        result = run("docker", "start", "-a", name, capture_output=True, text=True)
        lines = [s[6:] for s in result.stdout.splitlines() if s.startswith("PROBE=")]
        if len(lines) != 1:
            raise ValueError("missing or duplicate evidence")
        e = json.loads(lines[0])
        verdict = classify(e, module, relative, ids, digest)
        print("CONTROL", task["fingerprint"], label, verdict, json.dumps(e), flush=True)
        return verdict
    finally:
        run("docker", "rm", "-f", name, stdout=subprocess.DEVNULL)


def controls(task, folder, records):
    before, after = folder / "before", folder / "after"
    checkout(task, task["parent"], before)
    checkout(task, task["commit"], after)
    relative = task["module"].replace(".", "/") + ".py"
    if not (before / relative).is_file():
        relative = "src/" + relative
    test = task["test_file"]
    (before / test).parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(after / test, before / test)
    ids = task["fail_to_pass"].split("|")
    buggy_outcomes = []
    developer = []
    for i in (1, 2):
        for label, tree, expected in [("buggy", before, "assertion"), ("developer", after, "pass")]:
            verdict = probe(tree, task, relative, ids, label + str(i))
            if label == "buggy":
                buggy_outcomes.append(verdict)
            else:
                developer.append(verdict)
    if developer != ["pass", "pass"] or buggy_outcomes[0] not in ("assertion", "diagnostic_attribute_error"):
        print("INELIGIBLE", task["fingerprint"], buggy_outcomes, developer)
        return False
    if len(set(buggy_outcomes)) != 1:
        raise ValueError("unstable preflight")
    if buggy_outcomes[0] != "assertion":
        print("EXCLUDED from scoring: diagnostic replay only", task["fingerprint"])
    if task["fingerprint"] != CASES[1]:
        return True
    candidate = (after / relative).read_bytes().strip()
    if len(records) != 2 or {r["arm"] for r in records} != {"retrieval", "no_retrieval"}:
        raise ValueError("missing arm")
    for record in records:
        if sha256(candidate).hexdigest() != record["extracted_sha256"]:
            raise ValueError("public bytes differ from archived candidate")
        tree = folder / record["arm"]
        shutil.copytree(before, tree)
        if (tree / relative).read_bytes() == candidate:
            raise ValueError("no change")
        (tree / relative).write_bytes(candidate)
        for i in (1, 2):
            if probe(tree, task, relative, ids, record["arm"] + str(i)) != "pass":
                raise ValueError("unverified replay")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        build(Path(tmp))
    with (HERE.parent / "protocol/goldset-evaluation-sample.csv").open() as f:
        tasks = {t["fingerprint"]: t for t in csv.DictReader(f)}
    with (HERE / "replay.csv").open() as f:
        records = list(csv.DictReader(f))
    failed = []
    for fp in dict.fromkeys([*CASES, *(r["fingerprint"] for r in records)]):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                controls(tasks[fp], Path(tmp), [r for r in records if r["fingerprint"] == fp])
        except Exception as exc:
            failed.append(fp)
            print(fp, type(exc).__name__, str(exc)[:250])
    if failed:
        raise SystemExit("Unresolved: " + ", ".join(failed))
