"""Replay only the bundled authored fixtures in the verified shop image."""

import hashlib
import inspect
import json
import subprocess
import sys
import uuid

from study.prepare import BASE, CASES, replay, require, sha
from verify_shop import accepted


def bundle():
    audit = [
        json.loads(line) for line in (BASE / "audit.jsonl").read_text().splitlines()
    ]
    cases = {sha(c): c for c in CASES}
    require(len(cases) == len(audit) == 70, "fixture count")
    data = [
        (r["case_id"], cases.pop(r["case_sha256"]), r["missing_name"]) for r in audit
    ]
    expected = [[r["case_id"], r["before"], r["reference"]] for r in audit]
    script = (
        "import ast, copy, json, platform\n"
        + inspect.getsource(require)
        + inspect.getsource(replay)
        + "\nrows = "
        + repr(data)
        + """
require(platform.python_version() == '3.12.10', 'Python version mismatch')
print(json.dumps([[key, replay(c,'source',missing),
    replay(c,'reference',None) if c['reference'] is not None else None]
    for key,c,missing in rows]))
"""
    )
    return script.encode(), expected


def main(docker):
    shop = json.loads((BASE.parent / "evidence/shop-isolated.json").read_text())
    require(accepted(shop), "shop controls")
    image = shop["recorded_hinted_preview"]["python_tests"]["image"]
    script, expected = bundle()
    name = "repowise-" + uuid.uuid4().hex
    command = [
        docker,
        "run",
        "--rm",
        "--name",
        name,
        "--pull=never",
        "-i",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--pids-limit=16",
        "--memory=128m",
        "--cpus=0.5",
        "--ulimit",
        "cpu=5:5",
        "--entrypoint",
        "python",
        image,
        "-I",
        "-S",
        "-B",
        "-",
    ]
    try:
        result = subprocess.run(
            command, input=script, stdout=subprocess.PIPE, timeout=30, check=True
        )
    except subprocess.TimeoutExpired:
        subprocess.run([docker, "rm", "-f", name], timeout=10)
        raise
    actual = json.loads(result.stdout)
    folder = BASE.parents[2] / "private-phase4"
    folder.mkdir(exist_ok=True)
    path = folder / (name + ".json")
    with path.open("x") as stream:
        json.dump(
            dict(
                image=image,
                script_sha256=hashlib.sha256(script).hexdigest(),
                outcomes=actual,
            ),
            stream,
            indent=2,
        )
    print("Saved", path)
    require(actual == expected, "HOLD - unexpected fixture outcomes")
    print("PASS - 70 authored cases match. No model scoring.")


if __name__ == "__main__":
    main(sys.argv[1])
